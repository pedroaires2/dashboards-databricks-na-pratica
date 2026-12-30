"""Uma definição, duas saídas: prévia em HTML e dashboard do Databricks (AI/BI).

    python exemplos/painel.py        # grava saida/previa.html e saida/painel.lvdash.json

Os dados são fictícios e ficam dentro da própria consulta, sem depender de tabela.
Nada é enviado ao Databricks: o arquivo .lvdash.json é importado por você.
"""
import json
import math
import re
from pathlib import Path

MESES = ["2026-01-01", "2026-02-01", "2026-03-01", "2026-04-01", "2026-05-01", "2026-06-01"]
PRODUTOS = {"Bebidas": ["Água", "Café", "Suco"], "Limpeza": ["Detergente", "Sabão", "Esponja"], "Padaria": ["Pão", "Bolo", "Torrada"]}


def dados():
    linhas = []
    for m, mes in enumerate(MESES):
        for c, (categoria, itens) in enumerate(PRODUTOS.items()):
            for p, produto in enumerate(itens):
                venda = 900 + 260 * c - 170 * p + 45 * m * (1 if c != 1 else -1)
                linhas.append({"mes": mes, "categoria": categoria, "produto": produto, "venda": venda, "meta": 860 + 250 * c - 160 * p + 25 * m})
    return linhas


def literal(v):
    """Valor pronto para o SQL do Databricks. Sem o escape, um texto com aspas poderia virar comando."""
    if v is None:
        return "NULL"
    if isinstance(v, str):
        return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"
    if type(v) in (int, float) and math.isfinite(v):
        return repr(v)
    raise ValueError(f"tipo ou valor não aceito no SQL: {v!r}")


def sql(linhas):
    colunas = list(linhas[0])
    valores = ",\n  ".join("(" + ", ".join(literal(v) for v in linha.values()) + ")" for linha in linhas)
    return f"SELECT * FROM (VALUES\n  {valores}\n) AS t({', '.join(colunas)})"


DESTAQUE, CLARO, TEXTO, BOM, RUIM = "#0F766E", "#CCE7E3", "#1F2937", "#15803D", "#B91C1C"
BASE = {
    "$schema": "https://vega.github.io/schema/vega-lite/v6.json",
    "data": {"name": "databricks_query"},
    "width": "container", "height": "container",
    "autosize": {"type": "fit", "contains": "padding"},
    "config": {"view": {"stroke": None}, "font": "Inter, Segoe UI, sans-serif"},
}
LETRA = {"expr": "width < 420 ? 10 : 13"}  # responde à largura do cartão
MILHAR = "replace(format(datum.{}, ',.0f'), /,/g, '.')"  # 1.234, formato brasileiro
MES_AA = "split('Jan,Fev,Mar,Abr,Mai,Jun,Jul,Ago,Set,Out,Nov,Dez', ',')[toNumber(slice(datum.mes, 5, 7)) - 1] + '/' + slice(datum.mes, 2, 4)"


def evolucao():
    """Barras com a venda e linha com a meta, todos os pontos rotulados sem sobreposição."""
    x = {"field": "rotulo_mes", "type": "ordinal", "sort": {"field": "mes"}, "axis": {"title": None, "labelAngle": 0, "labelFontSize": 12, "ticks": False}}
    y = {"type": "quantitative", "axis": None}
    texto = {"type": "text", "fontSize": LETRA, "fontWeight": 600}
    return {**BASE, "transform": [
        {"calculate": MES_AA, "as": "rotulo_mes"},
        {"calculate": MILHAR.format("venda"), "as": "txt_venda"},
        {"calculate": MILHAR.format("meta"), "as": "txt_meta"},
        {"calculate": "max(datum.venda, datum.meta)", "as": "topo"},
    ], "encoding": {"x": x}, "layer": [
        {"mark": {"type": "bar", "color": CLARO, "cornerRadiusEnd": 4, "tooltip": True}, "encoding": {"y": {"field": "venda", **y}}},
        {"mark": {"type": "line", "color": DESTAQUE, "strokeWidth": 2, "point": {"color": DESTAQUE}}, "encoding": {"y": {"field": "meta", **y}}},
        # venda na base da barra e meta acima do que for mais alto: os números nunca se encontram
        {"mark": {**texto, "color": TEXTO, "baseline": "bottom", "dy": -6}, "encoding": {"y": {"datum": 0, **y}, "text": {"field": "txt_venda"}}},
        {"mark": {**texto, "color": DESTAQUE, "dy": -14}, "encoding": {"y": {"field": "topo", **y}, "text": {"field": "txt_meta"}}},
    ]}


def tabela():
    """Tabela que abre: clique na categoria para ver os produtos, sem nova consulta."""
    # altura fixa para 12 linhas: abrir uma categoria não muda o tamanho das outras
    y = {"field": "pos", "type": "quantitative", "axis": None, "scale": {"domain": [0.5, 12.5], "reverse": True, "nice": False, "zero": False}}
    def coluna(x, campo, alinhar="right", **k):
        cor = {"condition": {"test": "datum.atingido >= 1", "value": BOM}, "value": RUIM} if campo == "txt_atingido" else {"value": TEXTO}
        return {"mark": {"type": "text", "align": alinhar, "fontSize": LETRA, **k},
                "encoding": {"x": {"value": {"expr": f"width * {x}"}}, "y": y, "text": {"field": campo}, "color": cor}}
    return {**BASE, "transform": [
        {"calculate": "['categoria', 'produto']", "as": "nivel"},
        {"flatten": ["nivel"]},
        {"calculate": "datum.nivel === 'categoria' ? datum.categoria : datum.produto", "as": "item"},
        {"aggregate": [{"op": "sum", "field": "venda", "as": "venda"}, {"op": "sum", "field": "meta", "as": "meta"}], "groupby": ["categoria", "nivel", "item"]},
        {"joinaggregate": [{"op": "max", "field": "venda", "as": "venda_categoria"}], "groupby": ["categoria"]},
        {"filter": {"or": ["datum.nivel === 'categoria'", {"param": "aberta", "empty": False}]}},
        {"window": [{"op": "row_number", "as": "pos"}], "sort": [{"field": "venda_categoria", "order": "descending"}, {"field": "categoria"}, {"field": "nivel"}, {"field": "venda", "order": "descending"}]},
        # divide os totais; a média dos percentuais daria outro número
        {"calculate": "datum.venda / datum.meta", "as": "atingido"},
        {"calculate": "(datum.nivel === 'categoria' ? '▸ ' : '└ ') + datum.item", "as": "txt_item"},
        {"calculate": MILHAR.format("venda"), "as": "txt_venda"},
        {"calculate": "datum.pos - 0.46", "as": "y1"}, {"calculate": "datum.pos + 0.46", "as": "y2"},
        {"calculate": "replace(format(datum.atingido * 100, '.1f'), '.', ',') + '%'", "as": "txt_atingido"},
    ], "layer": [
        {"params": [{"name": "aberta", "select": {"type": "point", "fields": ["categoria"], "toggle": "true"}}],
         "mark": {"type": "rect", "cursor": "pointer", "cornerRadius": 4},
         "encoding": {"x": {"value": 0}, "x2": {"value": "width"}, "y": {**y, "field": "y1"}, "y2": {"field": "y2"}, "color": {"condition": {"test": "datum.nivel === 'categoria'", "value": "#DDEFEC"}, "value": "#F8FAFA"}}},
        coluna(0.02, "txt_item", "left"), coluna(0.72, "txt_venda"), coluna(0.97, "txt_atingido"),
    ]}


# nome, título, posição na grade de 12 colunas (x, y, largura, altura), desenho, campos agrupados, campos somados
VISUAIS = [
    ("evolucao", "Venda (barras) e meta (linha) por mês", (0, 2, 7, 7), evolucao(), ["mes"], ["venda", "meta"]),
    ("tabela", "Venda e % da meta | clique na categoria para abrir", (7, 2, 5, 7), tabela(), ["categoria", "produto"], ["venda", "meta"]),
]


def dashboard(linhas):
    itens = []
    for nome, titulo, pos, spec, dims, somas in VISUAIS:
        campos = [{"name": c, "expression": f"`{c}`"} for c in dims] + [{"name": c, "expression": f"SUM(`{c}`)"} for c in somas]
        itens.append({"position": dict(zip(("x", "y", "width", "height"), pos)), "widget": {
            "name": nome,
            "queries": [{"name": "main_query", "query": {"datasetName": "vendas", "fields": campos, "disaggregated": False}}],
            "spec": {"version": 1, "widgetType": "custom-vega-viz", "data": {"queryName": "main_query"},
                     "encodings": {"fields": [{"fieldName": c["name"]} for c in campos]},
                     "jsonSpec": {"type": "vega-lite", "spec": json.dumps(spec, ensure_ascii=False)},
                     "frame": {"showTitle": True, "title": titulo}}}})
    filtro = {"position": {"x": 0, "y": 0, "width": 12, "height": 2}, "widget": {
        "name": "filtro_categoria",
        "queries": [{"name": "q", "query": {"datasetName": "vendas", "fields": [{"name": "categoria", "expression": "`categoria`"}], "disaggregated": False}}],
        "spec": {"version": 2, "widgetType": "filter-multi-select", "encodings": {"fields": [{"fieldName": "categoria", "displayName": "Categoria", "queryName": "q"}]},
                 "frame": {"showTitle": True, "title": "Categoria"}}}}
    return {"datasets": [{"name": "vendas", "displayName": "Vendas (fictícias)", "queryLines": sql(linhas).splitlines(keepends=True)}],
            "pages": [{"name": "visao", "displayName": "Visão geral", "pageType": "PAGE_TYPE_CANVAS", "layoutVersion": "GRID_V1", "layout": [filtro, *itens]}]}


HTML = """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Prévia</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net; style-src 'unsafe-inline'; img-src data:; connect-src 'none'">
<script src="https://cdn.jsdelivr.net/npm/vega@6.4.6/build/vega.min.js" integrity="sha256-n7u41xRFDWp628eC0hzhEe27cd7UCFZ1CPbQqBX/Bqw=" crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@6.5.0/build/vega-lite.min.js" integrity="sha256-g+IV6E4wjuhoj6ZQO6Dxz4o8BcDWHfKEGguSv4aAngA=" crossorigin="anonymous"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@7.5.0/build/vega-embed.min.js" integrity="sha256-5TijVVrHSBqOzhSFJO3CiSg5ICHe/nOieTMpUGbh/is=" crossorigin="anonymous"></script>
<style>body{margin:0;padding:16px;background:#F1F5F4;color:#1F2937;font-family:Inter,Segoe UI,sans-serif}
#g{display:grid;grid-template-columns:repeat(12,1fr);gap:12px;margin-top:12px}.c{background:#fff;border-radius:12px;padding:14px;min-width:0}
h2{font-size:14.5px;margin:0 0 8px}.v{width:100%;height:330px}@media(max-width:800px){.c{grid-column:1/-1!important}}</style>
<label>Categoria <select id="f"><option value="">Todas</option></select></label><div id="g"></div>
<script>const D=__DADOS__,V=__VISUAIS__,f=document.getElementById('f'),g=document.getElementById('g');window.ERROS=[];window.VIEWS={};
[...new Set(D.map(r=>r.categoria))].forEach(c=>f.add(new Option(c,c)));
V.forEach(v=>{const c=document.createElement('div');c.className='c';c.style.gridColumn='span '+v.largura;const h=document.createElement('h2'),d=document.createElement('div');h.textContent=v.titulo;d.className='v';d.id=v.nome;c.append(h,d);g.append(c)});
// mesma conta do dashboard: agrupa pelas dimensões e soma as medidas
function agrupar(v){const m=new Map();for(const r of D){if(f.value&&r.categoria!==f.value)continue;const k=v.dims.map(d=>r[d]).join('|');
if(!m.has(k))m.set(k,Object.fromEntries([...v.dims.map(d=>[d,r[d]]),...v.somas.map(s=>[s,0])]));for(const s of v.somas)m.get(k)[s]+=r[s]}return[...m.values()]}
async function desenhar(){for(const v of V)try{VIEWS[v.nome]=(await vegaEmbed('#'+v.nome,{...v.spec,data:{name:'databricks_query',values:agrupar(v)}},{actions:false})).view}catch(e){ERROS.push(v.nome+': '+e.message);console.error(e)}}
f.onchange=desenhar;desenhar()</script></html>"""


def previa(linhas):
    visuais = [{"nome": n, "titulo": t, "largura": p[2], "spec": s, "dims": d, "somas": m} for n, t, p, s, d, m in VISUAIS]
    def js(o):
        # sem nenhum "<", um texto dos dados não consegue fechar a tag <script>
        return json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")
    partes = {"__DADOS__": js(linhas), "__VISUAIS__": js(visuais)}
    return re.sub("__DADOS__|__VISUAIS__", lambda m: partes[m.group()], HTML)


if __name__ == "__main__":
    pasta = Path(__file__).resolve().parent.parent / "saida"
    pasta.mkdir(exist_ok=True)
    linhas = dados()
    (pasta / "previa.html").write_text(previa(linhas), "utf-8")
    (pasta / "painel.lvdash.json").write_text(json.dumps(dashboard(linhas), ensure_ascii=False, indent=1), "utf-8")
    print("Gravado em", pasta)
