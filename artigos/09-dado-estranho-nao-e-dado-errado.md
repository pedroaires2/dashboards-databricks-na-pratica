# Dado estranho não é dado errado

## O problema

Um indicador cai de repente e depois volta ao normal. A reação imediata é culpar a carga e reprocessar. Outra tentação é filtrar o valor estranho e seguir.

## Como investigar

Antes de corrigir, procuro uma evidência que **não dependa da mesma origem**:

| Pergunta | Se for erro de carga | Se a queda for real |
|---|---|---|
| O volume total do dia caiu? | Provavelmente sim | Talvez não |
| Outra tabela, independente, mostra a queda? | Não | Sim |
| Outros indicadores da mesma tabela mudaram? | Provavelmente sim | Só se tiverem a mesma causa |
| Reprocessar muda o resultado? | Provavelmente sim | Não |

Nenhuma resposta decide sozinha, mas juntas elas indicam o caminho. Se a queda for real, a causa costuma estar fora dos dados, e quem confirma é a operação. "Corrigir" esse dado apagaria um fato.

Supor que o número vai se completar sozinho também é uma hipótese. Marque quando ela será conferida.

## Quando o dado está errado mesmo

Um exemplo comum é a razão que explode quando o divisor fica perto de zero. Poucas linhas inválidas bastam para distorcer a média. O caminho que sigo:

1. Comparar com o arquivo de origem: os valores já nascem assim?
2. Mostrar **os dois números** lado a lado: todos os registros, pela regra original, e só os válidos.
3. Criar um filtro para isolar os inválidos.
4. Apontar que a correção pertence a quem gera a base, não ao dashboard.

## O que ficou de regra

- Valor extremo é **sinalizado**, não apagado em silêncio.
- Separar na escrita o que os dados mostram do que eu suponho.
- Evento confirmado vira anotação. Daqui a um ano, alguém vai perguntar por aquele período.
- Média não resiste a extremo. Se a regra de negócio usa média, mostre a mediana ao lado antes de propor a troca.
