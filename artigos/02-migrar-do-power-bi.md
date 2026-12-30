# Migrar do Power BI para o Databricks sem perder a confiança de quem usa

## O problema

Migrar um dashboard parece um trabalho de desenho. Na prática, o difícil é descobrir de onde vem cada número e por que ele é calculado daquele jeito. Parte da regra está nas medidas, parte em views e parte digitada à mão dentro do modelo.

## O caminho que uso

1. **Inventariar.** Anoto o que existe em cada página: visuais, cálculos e o estado inicial dos filtros.
2. **Descer até a tabela bruta.** Abro cada view até chegar à origem. Um dashboard que parece usar poucas fontes pode depender de muitas tabelas, escondidas atrás de views.
3. **Procurar antes de criar.** A tabela "faltante" pode já existir no destino com outro nome. Nome e estrutura parecidos, porém, não bastam: é preciso comparar os valores.
4. **Validar os números** antes de desenhar.
5. **Prévia, rascunho, publicação**, com uma aprovação para cada passo.
6. **Desligar o antigo por último.** Até lá, é nele que as dúvidas se resolvem.

## Decisões que evitam retrabalho

**A regra antiga vale, mesmo quando parece errada.** Se eu corrijo uma regra durante a migração, ninguém sabe se a diferença veio da correção ou de um erro meu. Então mantenho, mostro o impacto e deixo a área decidir.

**Migrar não é copiar.** A migração é a hora de juntar abas parecidas, abrir com a resposta principal em uma frase e manter só os filtros que mudam a leitura. Uma página "Como usar" ajuda quem abre pela primeira vez.

**Uma tela por vez.** Cada página passa por validação, prévia e rascunho antes da próxima.

## Armadilhas comuns

| Situação | Efeito |
|---|---|
| Número com vírgula decimal descartado na conversão | O total sai menor, sem nenhum erro na tela |
| Filtro procurando `A` onde a base grava `a` | A regra deixa de ser aplicada em silêncio |
| Mês inicial fixo | O dashboard envelhece na virada do mês |
| Valores digitados dentro do modelo | Não existem em nenhuma tabela e se perdem com o arquivo |

A primeira armadilha some quando a conversão recusa o que não entende, em vez de descartar:

```python
import re
from decimal import Decimal

FORMATO = re.compile(r"-?(\d{1,3}(\.\d{3})+|\d+)(,\d+)?", re.ASCII)

def numero_br(texto):
    limpo = texto.strip()
    if not FORMATO.fullmatch(limpo):
        raise ValueError(f"não é um número brasileiro: {texto!r}")
    return Decimal(limpo.replace(".", "").replace(",", "."))

numero_br("1.234,56")  # Decimal('1234.56')
numero_br("1234.56")   # erro, em vez de um total errado
```

Use só em colunas que você sabe que estão no formato brasileiro: `1.234` será lido como mil duzentos e trinta e quatro.

A segunda aparece contando os valores antes de escrever o filtro:

```sql
SELECT situacao, COUNT(*) AS linhas
FROM catalogo.origem.vendas
GROUP BY situacao
ORDER BY linhas DESC;
```

Código: [numero_br.py](../exemplos/numero_br.py)

## Checklist para desligar o antigo

- [ ] Todas as páginas usadas têm substituta, e a área confirmou quais não usa
- [ ] Os números batem com o mesmo filtro, ou a diferença está explicada
- [ ] Os dados digitados à mão foram levados
- [ ] O arquivo original está guardado
- [ ] Ninguém mais consome as tabelas que seriam desligadas

Dashboard sem atualização não é prova de dashboard sem uso.
