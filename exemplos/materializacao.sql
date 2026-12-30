-- Modelo de materialização para dashboards. Troque os nomes antes de usar.
-- Sintaxe conferida na documentação do Databricks; este arquivo não foi executado.

-- 1. Primeira carga: a tabela já nasce com as chaves dos filtros mais usados (até quatro).
CREATE TABLE IF NOT EXISTS catalogo.painel.vendas_diarias
CLUSTER BY (data_venda, categoria)
AS
SELECT data_venda, categoria, produto, canal,
       SUM(valor)      AS venda,
       SUM(custo)      AS custo,       -- guarde as somas; a razão é calculada no visual
       SUM(quantidade) AS quantidade
FROM catalogo.origem.vendas
GROUP BY ALL;

-- 2. Trava: REPLACE WHERE com origem vazia pode apagar o período inteiro. Pare antes.
SELECT assert_true(COUNT(*) > 0, 'Origem sem dados no período: carga interrompida')
FROM catalogo.origem.vendas
WHERE data_venda >= DATE'2026-01-01';

-- 3. Carga recorrente: troca o período em uma única operação.
--    Quem consulta vê a versão antiga ou a nova, nunca a tabela pela metade.
INSERT INTO TABLE catalogo.painel.vendas_diarias
REPLACE WHERE data_venda >= DATE'2026-01-01'
SELECT data_venda, categoria, produto, canal,
       SUM(valor), SUM(custo), SUM(quantidade)
FROM catalogo.origem.vendas
WHERE data_venda >= DATE'2026-01-01'
GROUP BY ALL;

-- 4. Organização incremental dos arquivos.
OPTIMIZE catalogo.painel.vendas_diarias;

-- Tabela que já existia sem clustering, ou troca de chaves:
--   ALTER TABLE catalogo.painel.vendas_diarias CLUSTER BY (data_venda, categoria);
--   OPTIMIZE catalogo.painel.vendas_diarias FULL;   -- reorganiza o histórico; pode levar horas

-- 5. Conferência: o total materializado precisa fechar com a origem.
SELECT (SELECT SUM(venda) FROM catalogo.painel.vendas_diarias WHERE data_venda >= DATE'2026-01-01') AS materializado,
       (SELECT SUM(valor) FROM catalogo.origem.vendas        WHERE data_venda >= DATE'2026-01-01') AS origem;
