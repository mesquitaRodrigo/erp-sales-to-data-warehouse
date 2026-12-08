-- Transform script to create fato_vendas from Raw Layer
--
-- Canonical fato_vendas model, the same one produced by
-- etl/transform/build_curated_layer.py and expected by
-- sql/dw/create_dw_schema.sql and sql/analytics/*.sql:
--
--     id_pedido, data_pedido, id_cliente, id_produto,
--     quantidade, preco_unitario, valor_total
--
-- valor_total = quantidade * preco_unitario.
-- There is no `status` column in pedidos and no `subtotal` column
-- in itens_pedido in the ERP schema (sql/ddl/create_erp_schema.sql),
-- so this query does not reference them.
--
-- Used to populate the Curated Layer (data/curated/fato_vendas.parquet)
-- Note: This SQL is designed to work with DuckDB on Parquet files
-- Replace 'data/raw/' with actual path to raw layer

SELECT
    p.id_pedido,
    p.data_pedido,
    p.id_cliente,
    ip.id_produto,
    ip.quantidade,
    ip.preco_unitario,
    ip.quantidade * ip.preco_unitario AS valor_total
FROM read_parquet('data/raw/itens_pedido.parquet') ip
INNER JOIN read_parquet('data/raw/pedidos.parquet') p ON ip.id_pedido = p.id_pedido;
