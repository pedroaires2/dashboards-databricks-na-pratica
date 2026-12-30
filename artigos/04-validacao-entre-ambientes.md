# Validação cruzada: Power BI, Athena e Databricks dizendo a mesma coisa

## O problema

Na migração, o mesmo número passa por três motores: DAX no Power BI (ou no Fabric), SQL no Athena e SQL no Databricks. Quando um deles diverge, a pergunta "qual está certo?" pode consumir dias se a comparação não tiver método.

## A ordem que uso

| Passo | O que comparo | O que revela |
|---|---|---|
| 1 | Total da tela, com o mesmo filtro de abertura | Filtro esquecido, a causa mais comum |
| 2 | O mesmo total aberto por período e por grupo | Período incompleto, regra diferente |
| 3 | Linha a linha, incluindo textos | Cadastro e arredondamento |
| 4 | Quantidade de linhas e chaves repetidas | Junção que multiplica valores |
| 5 | Arquivo de origem | Se o erro nasceu antes da carga |

Total igual não encerra a conversa: dois erros podem se compensar. Por isso desço até a linha sempre que o volume permite.

## As falsas diferenças

**Espaço e maiúsculas.** `"Escova"` e `"Escova "` podem ser duas categorias em uma base e uma só na outra.

**O texto `nan`.** Uma coluna numérica guardada como texto pode ter `nan` no meio dos valores. Conforme o motor e a conversão, a soma ignora essas linhas ou o total inteiro vira `NaN`. O comparador deste repositório denuncia o `NaN` em vez de escondê-lo.

**Período em aberto.** O mês corrente costuma divergir, porque cada ambiente atualiza em um horário. Compare primeiro meses fechados.

**Classificação diferente.** Uma categoria pode aparecer menor em uma base sem que nenhum valor tenha sumido, porque a outra mantém junto um subgrupo que ela separa. Muitas vezes, a solução é explicar na tela, não mudar o cálculo.

## Exemplo

```python
from comparar import comparar

r = comparar(linhas_power_bi, linhas_databricks, ["mes", "categoria"], ["venda"])
r["igual"]       # False
r["diferentes"]  # [(chave, medida, valor_a, valor_b)]
r["invalidos"]   # onde apareceu NaN
```

A tolerância padrão é de um centavo. Vazio e zero são tratados como diferentes, e uma comparação sem nenhuma linha em comum não conta como sucesso.

## Como relatar

Quantas linhas foram conferidas, quantas diferem, por quê e **o que não foi conferido**. Amostra é amostra, e precisa estar escrita assim.

Código: [comparar.py](../exemplos/comparar.py)
