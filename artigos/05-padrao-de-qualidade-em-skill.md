# Padrão de qualidade em forma de skill

## O problema

O primeiro dashboard aprovado custa várias rodadas: rótulo ilegível, eixo com data crua, cor sem significado. No segundo, tudo se repete, porque o aprendizado ficou na conversa.

## A decisão

Transformei as correções em uma **skill**: uma pasta com instruções, peças prontas e verificações que um assistente de IA (uso o Claude Code) lê antes de começar. Um documento de padrão depende de alguém lembrar de abrir. A skill pode ser acionada sozinha quando o pedido combina com ela.

As regras se dividem em três padrões.

### Visual

- A tela abre com a resposta em uma frase, depois indicadores, evolução e detalhe.
- Mês no eixo como `Nov/26`, nunca `2026-11-01`.
- Todo ponto tem rótulo legível. Se não couber, reduzo séries, não a letra.
- Verde e vermelho só para bom e ruim. Quando subir é ruim, inverto a condição, não as cores.
- A mesma entidade tem a mesma cor em todas as abas.

### Engenharia

- Reutilizar tabela existente antes de criar outra.
- Somar numerador e denominador e dividir no visual.
- Separar a consulta leve (indicadores) da pesada (detalhe), para a página abrir rápido.
- Toda consulta é executada antes de ir para o dashboard.

### Responsividade e interatividade

- Conferir em duas larguras. Uma tela boa no monitor pode cortar textos na largura de um notebook.
- Filtro, limpar filtro, clique, ordenação, busca e "sem dados" fazem parte do teste.
- Se um filtro não afeta um visual, a descrição avisa.

## As travas valem mais que o estilo

| Trava | Por quê |
|---|---|
| Leitura por padrão, gravação só com aprovação | Consultar não deve alterar nada |
| Rascunho e publicação são duas aprovações | Aprovar o desenho não é autorizar a mudança para todos |
| Login feito pela pessoa, no terminal dela | Senha e chave não devem entrar na conversa nem na skill |
| O script de gravação simula por padrão | Rodar sem querer não grava nada |
| Dizer o que não foi testado | Silêncio parece garantia |

Uma segunda skill, menor, só confere no início se os três ambientes estão conectados. Ela não guarda segredo: usa o login que já existe na máquina.

## O que não funciona

- **Regra sem motivo.** Com o porquê escrito, fica mais fácil decidir os casos não previstos.
- **Padrão que muda sozinho.** Uma ideia nova fica no projeto até ser aprovada; só então entra na skill.
- **Confiar sem conferir.** A skill evita repetir erros conhecidos, mas a revisão continua sendo humana.

Modelo para adaptar: [SKILL.md](../modelo-de-skill/SKILL.md)
