-- Daily revenue
--
-- This query reads from the Curated Layer (data/curated/)
--
-- Revenue per day, not per month: the sample data covers January
-- and February 2024 only partially (15 orders in January, 5 in
-- February), so monthly revenue looks like a drop when it is
-- actually a truncated month. Daily revenue is comparable across
-- the whole period.

SELECT
    f.data_pedido AS data,
    COUNT(DISTINCT f.id_pedido) AS total_pedidos,
    SUM(f.valor_total) AS receita_total
FROM read_parquet('data/curated/fato_vendas.parquet') f
GROUP BY f.data_pedido
ORDER BY f.data_pedido;
