-- Revenue concentration by product
--
-- This query reads from the Curated Layer (data/curated/)
--
-- Share of total revenue per product, ordered by revenue, with the
-- cumulative share. On the seed data the top product alone is
-- 35,7% of revenue and the top 3 products are 69,1%.

WITH receita_produto AS (
    SELECT
        dp.nome AS produto,
        SUM(f.valor_total) AS receita_total
    FROM read_parquet('data/curated/fato_vendas.parquet') f
    INNER JOIN read_parquet('data/curated/dim_produto.parquet') dp
        ON f.id_produto = dp.id_produto
    GROUP BY dp.nome
),
total AS (
    SELECT SUM(receita_total) AS receita_total FROM receita_produto
)
SELECT
    rp.produto,
    rp.receita_total,
    rp.receita_total / t.receita_total AS participacao,
    SUM(rp.receita_total) OVER (ORDER BY rp.receita_total DESC)
        / t.receita_total AS participacao_acumulada
FROM receita_produto rp
CROSS JOIN total t
ORDER BY rp.receita_total DESC;
