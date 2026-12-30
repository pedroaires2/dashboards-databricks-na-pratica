# Dashboards no Databricks, na prática

O que aprendi migrando dashboards do Power BI para o Databricks: como desenhar em HTML e Vega-Lite, provar que os números batem, preparar as tabelas e publicar sem quebrar o trabalho de ninguém.

Cada texto trata de um problema comum, da decisão que recomendo e do que ela custa. **Não há dados, nomes nem código de empresa aqui:** as situações foram generalizadas, e os exemplos são fictícios e foram escritos para este repositório.

![Prévia gerada pelo exemplo: gráfico de venda e meta por mês ao lado de uma tabela que abre por categoria](imagens/previa.png)

## Textos

| # | Tema | A pergunta que responde |
|---|---|---|
| 1 | [Do HTML ao Vega-Lite](artigos/01-do-html-ao-vega-lite.md) | Como aprovar o visual antes de mexer no dashboard? |
| 2 | [Migrar do Power BI](artigos/02-migrar-do-power-bi.md) | Por onde começar e quando desligar o antigo? |
| 3 | [Materialização e Liquid Clustering](artigos/03-materializacao-e-liquid-clustering.md) | Como deixar a consulta leve sem criar um risco na carga? |
| 4 | [Validação entre três ambientes](artigos/04-validacao-entre-ambientes.md) | Como provar que Power BI, Athena e Databricks dizem o mesmo? |
| 5 | [Padrão de qualidade em forma de skill](artigos/05-padrao-de-qualidade-em-skill.md) | Como manter a qualidade quando há vários dashboards? |
| 6 | [Tabelas interativas e responsivas](artigos/06-tabelas-interativas-e-responsivas.md) | Até onde levar a interação sem perder velocidade? |
| 7 | [Publicar sem sobrescrever ninguém](artigos/07-publicar-sem-sobrescrever.md) | Como editar um dashboard que outras pessoas também editam? |
| 8 | [Trocar um job sem quebrar dashboards](artigos/08-trocar-um-job-sem-quebrar.md) | Como mexer na carga de tabelas em uso? |
| 9 | [Dado estranho não é dado errado](artigos/09-dado-estranho-nao-e-dado-errado.md) | Como investigar antes de corrigir? |

## Código

| Arquivo | O que faz |
|---|---|
| [painel.py](exemplos/painel.py) | De uma única definição, gera a prévia em HTML e o arquivo do dashboard |
| [comparar.py](exemplos/comparar.py) | Compara resultados de dois ambientes e mostra só as diferenças |
| [numero_br.py](exemplos/numero_br.py) | Converte número brasileiro e recusa o que não reconhece |
| [publicacao_segura.py](exemplos/publicacao_segura.py) | Detecta se outra pessoa mudou o dashboard antes de você gravar |
| [materializacao.sql](exemplos/materializacao.sql) | Modelo de tabela materializada com carga atômica |
| [SKILL.md](modelo-de-skill/SKILL.md) | Modelo de skill para adaptar ao seu time |

## Como rodar

Só precisa de Python 3, sem instalar pacotes. Usei a versão 3.11.

```
python exemplos/painel.py
python exemplos/comparar.py
python -m unittest discover -s testes
```

Abra `saida/previa.html` no navegador. Ela precisa de internet para carregar o Vega-Lite.

## Segurança do código

- Não há senha, chave nem token, e nenhum exemplo se conecta a um ambiente de dados.
- Textos recebem escape antes de entrar no SQL ou no HTML, com testes para isso.
- A prévia carrega bibliotecas com versão exata e verificação de integridade.
- São exemplos de estudo. Revise antes de usar com dados reais.

## O que foi testado

- Os testes automáticos e a prévia, com o clique na tabela, o filtro e uma tela estreita.
- **Não testado:** a importação de `painel.lvdash.json` no Databricks e a execução de `materializacao.sql`. A sintaxe de clustering e da troca de período foi conferida na documentação.

## Autor

Pedro Aires · [LinkedIn](https://www.linkedin.com/in/pedroaires14/)
