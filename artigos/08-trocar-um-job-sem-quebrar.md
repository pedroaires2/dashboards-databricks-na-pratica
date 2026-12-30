# Trocar um job sem quebrar os dashboards

## O problema

Imagine um job com várias tarefas SQL que alimenta tabelas usadas por dashboards. Mudar uma regra exige editar consultas separadas. A ideia é juntar tudo em um notebook, sem que ninguém perceba a troca.

## A sequência

1. **Descobrir quem consome.** Procure as tabelas nas consultas dos dashboards que você consegue ver. Anote também o que você não conseguiu verificar.
2. **Guardar a configuração e o SQL do job.** Abra a cópia e confira, inclusive os acentos. Backup que não foi lido não é backup.
3. **Validar sem gravar.** Compare o resultado das consultas novas com as tabelas atuais.
4. **Pausar o antigo e rodar o novo uma vez.** Os dois ao mesmo tempo gravariam nas mesmas tabelas.
5. **Conferir** colunas, linhas, totais e cada consulta dos dashboards.
6. **Agendar o novo** e só depois apagar o antigo, porque a exclusão não tem volta.

No Databricks, agendar um notebook também cria um job. O ganho não é "não ter job", e sim ter uma tarefa só e um único lugar para mudar a regra.

## Comparar sem gravar

Esta consulta só lê. Ela conta as linhas que existem em um lado e não no outro, inclusive repetidas:

```sql
WITH nova AS (
  SELECT data_venda, categoria, SUM(valor) AS venda
  FROM catalogo.origem.vendas
  GROUP BY data_venda, categoria
), atual AS (
  SELECT data_venda, categoria, venda
  FROM catalogo.painel.vendas_por_categoria
)
SELECT 'só na nova' AS lado, COUNT(*) AS linhas
FROM (SELECT * FROM nova EXCEPT ALL SELECT * FROM atual) AS a
UNION ALL
SELECT 'só na atual', COUNT(*)
FROM (SELECT * FROM atual EXCEPT ALL SELECT * FROM nova) AS b;
```

Zero nos dois lados é o resultado esperado. Se os valores forem `DOUBLE`, arredonde os dois lados antes, porque a última casa pode variar.

## O horário também é regra de negócio

Dois problemas costumam passar despercebidos:

- O dashboard atualiza **antes** da carga e usa sempre os dados do dia anterior.
- Um indicador aparece zerado na véspera, porque a carga roda antes de um dos dados chegar.

As consultas estão corretas; a ordem, não. A correção é alinhar a sequência:

```
chegada da origem  →  materialização  →  atualização do dashboard
```

Para escolher o horário, veja quando a origem terminou nas últimas semanas e deixe uma folga. É uma aposta com base no histórico: se a origem atrasar além da folga, o problema volta. Uma evolução possível é disparar pela chegada do dado, não pelo relógio.

## Checklist

- [ ] Consumidores listados, com o que não foi possível verificar
- [ ] Cópia da configuração e do SQL lida e conferida
- [ ] Carga atômica e com trava para origem vazia
- [ ] Execução agendada conferida, não só a manual
- [ ] Alerta de falha configurado
