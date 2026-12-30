# Tabelas interativas e responsivas em Vega-Lite

## O problema

Quem vem do Power BI espera abrir níveis, ordenar e pesquisar. Eu queria isso no mesmo visual, com barra dentro da célula e cor por faixa, e sem uma nova consulta a cada clique.

## A decisão

Desenhar a tabela em Vega-Lite. Ela recebe as linhas uma vez e resolve a interação no navegador:

```python
{"flatten": ["nivel"]}                        # cada linha vira categoria e produto
{"aggregate": [...], "groupby": ["categoria", "nivel", "item"]}
{"filter": {"or": ["datum.nivel === 'categoria'",
                   {"param": "aberta", "empty": False}]}}
{"window": [{"op": "row_number", "as": "pos"}], "sort": [...]}
```

O clique grava a categoria em `aberta`, o filtro deixa passar os produtos dela e a posição é recalculada. O exemplo do repositório traz só esse mecanismo; ordenação, busca e páginas seguem a mesma ideia, com outros parâmetros.

## Abrir ou navegar?

Há dois comportamentos possíveis:

- **Abrir a linha** atende bem a dois ou três níveis.
- **Ir para o próximo nível**, com o caminho no topo e botões para ver um nível inteiro, funciona melhor quando há muitos níveis.

## Responsividade

A largura do cartão está disponível nas expressões:

```json
"fontSize": { "expr": "width < 420 ? 10 : 13" }
```

As colunas ficam em porcentagem da largura. A altura das linhas não depende de quantas estão abertas, então abrir um item não encolhe os outros.

Quando símbolos ou rótulos quase se encostam, desloco só os que colidem. Deslocar todos faz o gráfico parecer fora do eixo.

## Os limites

- **Volume.** A documentação informa [15 mil linhas para a maioria dos gráficos](https://docs.databricks.com/aws/en/dashboards/limits), sem citar os personalizados. Trato como limite, ordeno pelo mais importante e aviso na tela.
- **Clicar em um visual para filtrar os outros.** Em visual com camadas, isso exige um parâmetro chamado [`databricks_mark_selection`](https://docs.databricks.com/aws/en/dashboards/manage/visualizations/custom-visualizations) e só alcança visuais do mesmo conjunto de dados. Se cada clique refizer consultas pesadas, um filtro comum no topo pode atender melhor.
- **Manutenção.** Uma tabela dessas é código. Se a nativa atende, a nativa é mais simples de manter.

Código: função `tabela()` em [painel.py](../exemplos/painel.py)
