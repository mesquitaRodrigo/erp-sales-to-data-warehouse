-- Transform script to create dim_produto from Raw Layer
--
-- Canonical dim_produto model, the same one produced by
-- etl/transform/build_curated_layer.py and expected by
-- sql/dw/create_dw_schema.sql and sql/analytics/*.sql:
--
--     id_produto, nome, categoria, preco
--
-- There is no `estoque`, `data_cadastro`, `ativo` or
-- `extract_timestamp` column in produtos in the ERP schema
-- (sql/ddl/create_erp_schema.sql), so this query does not
-- reference them.
--
-- Used to populate the Curated Layer (data/curated/dim_produto.parquet)
-- Note: This SQL is designed to work with DuckDB on Parquet files
-- Replace 'data/raw/' with actual path to raw layer

SELECT
    id_produto,
    nome,
    categoria,
    preco
FROM read_parquet('data/raw/produtos.parquet');
