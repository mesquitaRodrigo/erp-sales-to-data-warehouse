-- Calculate average ticket per order (average sale value)
-- This query reads from the Curated Layer (data/curated/)
-- Ticket = total revenue / number of orders
-- Previously AVG(valor_total) averaged per item line (R$ 1.066,74),
-- not per order (R$ 2.453,50)

SELECT
    AVG(total_pedido) AS ticket_medio,
    COUNT(*) AS total_pedidos,
    SUM(total_pedido) AS receita_total
FROM (
    SELECT
        f.id_pedido,
        SUM(f.valor_total) AS total_pedido
    FROM read_parquet('data/curated/fato_vendas.parquet') f
    GROUP BY f.id_pedido
) pedidos;
