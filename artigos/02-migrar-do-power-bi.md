# Migrar do Power BI para o Databricks sem perder a confiança de quem usa

## O problema

Migrar um dashboard parece um trabalho de desenho. Na prática, o difícil é descobrir de onde vem cada número e por que ele é calculado daquele jeito. Parte da regra está nas medidas, parte em views e parte digitada à mão dentro do modelo.

## O caminho que uso

1. **Inventariar.** Listo páginas, medidas, filtros e os valores que já vêm selecionados na abertura.
2. **Descer até a tabela bruta.** Abro cada view até chegar à origem. Um dashboard que parece usar poucas fontes pode depender de muitas tabelas, escondidas atrás de views.
3. **Procurar antes de criar.** A tabela "faltante" pode já existir no destino com outro nome. Nome e estrutura parecidos, porém, não bastam: é preciso comparar os valores.
4. **Validar os números** antes de desenhar.
5. **Prévia, rascunho, publicação**, com uma aprovação para cada passo.
6. **Desligar o antigo por último.** Até lá, ele é a referência visual e técnica.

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

## Checklist para desligar o antigo

- [ ] Todas as páginas usadas têm substituta, e a área confirmou quais não usa
- [ ] Os números batem com o mesmo filtro, ou a diferença está explicada
- [ ] Os dados digitados à mão foram levados
- [ ] O arquivo original está guardado
- [ ] Ninguém mais consome as tabelas que seriam desligadas

Dashboard sem atualização não é prova de dashboard sem uso.
