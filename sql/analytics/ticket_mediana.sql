-- Median ticket per order
--
-- This query reads from the Curated Layer (data/curated/)
--
-- Median is more robust than the mean ticket: a few large orders
-- pull the mean up, while the median shows the typical order.
-- On the seed data the mean ticket is R$ 2.453,50 and the median
-- is R$ 2.000,00.

SELECT
    MEDIAN(total_pedido) AS ticket_mediana,
    COUNT(*) AS total_pedidos,
    SUM(total_pedido) AS receita_total
FROM (
    SELECT
        f.id_pedido,
        SUM(f.valor_total) AS total_pedido
    FROM read_parquet('data/curated/fato_vendas.parquet') f
    GROUP BY f.id_pedido
) pedidos;
