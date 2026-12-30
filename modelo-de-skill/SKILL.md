---
name: padrao-de-dashboards
description: Padrão do time para criar, migrar e revisar dashboards no Databricks com visuais em Vega-Lite. Use quando o pedido for criar ou migrar uma tela, montar prévia, ajustar gráfico, tabela, filtro, cor ou rótulo, ou validar números de um dashboard.
---

# Padrão de dashboards

Modelo para adaptar. Troque o que está entre `<>` e apague o que não servir.

## Regras

1. **Prévia antes de qualquer mudança visual**, para que a pessoa veja o resultado antes de o dashboard mudar.
2. **Uma aprovação para gravar o rascunho e outra para publicar.**
3. **O dashboard sai da mesma definição da prévia.** Não refazer o visual à parte.
4. **Reutilizar antes de criar.** Tabela ou view nova só com pedido explícito.
5. **A regra de cálculo da origem vale.** Se parecer errada, mostrar o impacto e deixar a pessoa decidir.

## Segurança

- Somente leitura por padrão. Criar, alterar, publicar ou apagar exige confirmação, por ação.
- Nunca pedir, digitar ou gravar senha, chave ou token. O login é feito pela pessoa.
- Comparar com a versão atual antes de gravar, para não apagar o trabalho de outros.

## Fluxo

1. Entender a tela de origem: páginas, medidas, filtros e valores de abertura.
2. Ligar cada campo à tabela de origem.
3. Validar os números com o mesmo filtro.
4. Montar a prévia e conferi-la.
5. Executar todas as consultas.
6. Gravar o rascunho, reler e entregar o link.
7. Publicar, com nova aprovação.

## Visual

- Ordem: frase com a resposta, indicadores, evolução, detalhe.
- Paleta: principal `<cor>`, comparação `<cor>`, bom `<cor>`, ruim `<cor>`.
- Mês como `Nov/26`. Números em formato brasileiro. Vazio vira `—`.
- Rótulo legível em cada ponto.

## Conferir antes de mostrar

- [ ] Larguras de `<monitor>` e `<notebook>` px, sem texto cortado ou sobreposto
- [ ] Filtro, limpar filtro, clique, ordenação e busca
- [ ] Seleção sem dados mostra uma mensagem
- [ ] Nenhum erro no console
- [ ] Números iguais à origem, ou diferença explicada

## Entrega

Dizer o que mudou, o que foi conferido e **o que não foi**.
