# Materialização e Liquid Clustering: consulta leve, carga sem susto

## O problema

Um dashboard que agrega a tabela detalhada a cada filtro paga o mesmo cálculo muitas vezes. Materializar faz a conta uma vez, na carga. Só que a carga vira um ponto de falha: se ela apaga e depois insere, há minutos em que a tabela está incompleta, e alguém pode abrir o dashboard bem nessa hora.

## A decisão

**1. Materializar no grão da tela.** Só as colunas que aparecem ou filtram. Guardo somas e deixo a divisão para o visual, porque média de percentuais não é o percentual do total.

**2. Agrupar pelas colunas filtradas.**

```sql
CREATE TABLE catalogo.painel.vendas_diarias
CLUSTER BY (data_venda, categoria)
AS SELECT ...
```

Segundo a [documentação](https://docs.databricks.com/aws/en/delta/clustering):

- são até **quatro chaves**, e usar mais nem sempre ajuda;
- se duas colunas são muito correlacionadas, basta uma;
- as chaves precisam ter estatísticas, coletadas por padrão nas primeiras 32 colunas;
- não combina com partição nem com `ZORDER`: ele substitui os dois.

**3. Trocar o período em uma operação só.**

```sql
INSERT INTO TABLE catalogo.painel.vendas_diarias
REPLACE WHERE data_venda >= DATE'2026-01-01'
SELECT ... WHERE data_venda >= DATE'2026-01-01'
```

No lugar de `DELETE` seguido de `INSERT`, quem consulta vê a versão antiga ou a nova.

> **Cuidado:** com a origem vazia, o `REPLACE WHERE` [pode apagar as linhas do período](https://docs.databricks.com/aws/en/delta/selective-overwrite). Por isso a carga confere antes se há dados e para se não houver.

## Mudar a chave não reorganiza o passado

`ALTER TABLE ... CLUSTER BY` vale para o que vier depois, e o `OPTIMIZE` comum é incremental. Para reorganizar todo o histórico existe o `OPTIMIZE ... FULL`, que pode levar horas em tabela grande.

## Quando a lentidão não é da tabela

Uma carga pode parecer travada na gravação quando, na verdade, disputa recursos. Em um cluster pequeno e compartilhado, o agendador pode interromper tarefas que depois são refeitas. Nesse caso, mudar as chaves da tabela não resolve; mudar o compute, para serverless por exemplo, pode resolver.

Por isso, olho as tarefas do Spark antes de mexer na tabela: quantas terminaram, quantas foram refeitas e quem mais usa o cluster.

Outro cuidado é o fim do job. Se a limpeza de uma tabela temporária falha, a carga inteira pode se repetir, mesmo com o resultado já gravado e validado. Limpeza que não é crítica deve gerar aviso; validação que falha deve parar tudo.

## Como medir o ganho

Não publico aqui um "ficou X vezes mais rápido", porque não medi antes e depois em condições iguais. Para medir:

1. Escolha as consultas reais do dashboard, com os filtros de abertura.
2. Rode sem cache de resultado, no mesmo warehouse, algumas vezes.
3. Compare **bytes e arquivos lidos**, além do tempo, que varia com a concorrência.
4. Mude uma coisa por vez: materialização primeiro, chaves depois.

Modelo completo: [materializacao.sql](../exemplos/materializacao.sql)
