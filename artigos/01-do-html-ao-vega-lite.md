# Do HTML ao Vega-Lite: aprovar o visual antes de mexer no dashboard

## O problema

Editar um dashboard direto no Databricks para "ver como fica" custa caro: cada ajuste exige gravar de novo, e quem edita junto encontra uma tela pela metade. Mostrar um desenho estático também não resolve, porque o que foi aprovado nunca sai igual.

O mesmo acontece quando a prévia usa um visual e o dashboard é montado com outro. Os números podem estar certos, mas não é a tela aprovada, e o trabalho volta.

## A decisão

**Uma única definição gera as duas saídas.** O mesmo objeto Python que descreve o gráfico vai para uma página HTML local e para o JSON do dashboard.

```
definição (consulta + campos + Vega-Lite)
        ├── previa.html          para aprovar
        └── painel.lvdash.json   para gravar
```

Isso funciona porque o visual personalizado do Databricks, hoje em [Public Preview](https://docs.databricks.com/aws/en/dashboards/manage/visualizations/custom-visualizations), aceita Vega-Lite, que também roda em qualquer página HTML. A ponte é o nome da fonte de dados:

```json
{ "data": { "name": "databricks_query" }, "width": "container", "height": "container" }
```

No Databricks, a plataforma preenche `databricks_query`. Na prévia, quem preenche é a página:

```js
vegaEmbed('#grafico', {...spec, data: {name: 'databricks_query', values: linhas}})
```

## O que traduzir do HTML

| No HTML | No Vega-Lite |
|---|---|
| Cartão com número grande | Camadas de `text` com posição em % da largura |
| Barra de progresso | Dois `rect`: trilho e valor |
| Tabela com zebra | `rect` por linha, com `text` por cima |
| Clique que abre a linha | `params` com seleção do tipo `point` |
| Media query | `expr` usando `width` |

Os filtros eu deixo nativos, porque eles já conversam com as consultas da página.

## Segurança da prévia

Os dados entram em um SQL e em uma página HTML, e nos dois lugares um texto pode virar comando. Por isso o exemplo faz o escape antes de montar cada um:

```python
def literal(v):  # texto para o SQL do Databricks (resumo)
    return "'" + v.replace("\\", "\\\\").replace("'", "\\'") + "'"

def js(o):       # dados dentro da tag <script>
    return json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")
```

As bibliotecas têm versão exata e `integrity`: se o arquivo do CDN mudar, o navegador não executa. A página também bloqueia o envio de dados por `fetch`. Mesmo assim, a prévia contém os dados que você colocou nela: trate o HTML com o mesmo cuidado que a base.

## Cuidados

- **Texto não quebra linha sozinho.** Frase longa precisa ser encurtada ou dividida.
- **Use os dados da própria consulta na prévia.** Com dados inventados, ela prova o desenho, mas não o resultado.
- **A prévia não é o Databricks.** Fonte, altura e filtros variam um pouco, então o rascunho ainda precisa ser aberto e olhado.

Código: [painel.py](../exemplos/painel.py)
