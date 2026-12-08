"""Tests for the SQL transforms in sql/transform/.

Each SQL file must produce the same canonical model as the Python
implementation in build_curated_layer.py, run against the same
synthetic raw data.
"""

from pathlib import Path

import duckdb
import pandas as pd
from pandas.testing import assert_frame_equal

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_sql(path, workspace):
    sql = (REPO_ROOT / path).read_text()
    return duckdb.connect().execute(sql).fetchdf()


def sorted_df(df):
    return df.sort_values(by=list(df.columns)).reset_index(drop=True)


def test_sql_dim_cliente_matches_python(curated, workspace):
    result = run_sql("sql/transform/dim_cliente.sql", workspace)
    expected = curated["dim_cliente"]
    assert_frame_equal(sorted_df(result), sorted_df(expected), check_dtype=False)


def test_sql_dim_produto_matches_python(curated, workspace):
    result = run_sql("sql/transform/dim_produto.sql", workspace)
    expected = curated["dim_produto"]
    assert_frame_equal(sorted_df(result), sorted_df(expected), check_dtype=False)


def test_sql_fato_vendas_matches_python(curated, workspace):
    result = run_sql("sql/transform/fato_vendas.sql", workspace)
    expected = curated["fato_vendas"]
    # DuckDB returns data_pedido as a date; compare as strings.
    result["data_pedido"] = pd.to_datetime(result["data_pedido"]).dt.strftime("%Y-%m-%d")
    expected = expected.copy()
    expected["data_pedido"] = pd.to_datetime(expected["data_pedido"]).dt.strftime("%Y-%m-%d")
    assert_frame_equal(sorted_df(result), sorted_df(expected), check_dtype=False)


def test_sql_fato_vendas_valor_total_rule(workspace):
    result = run_sql("sql/transform/fato_vendas.sql", workspace)
    assert list(result.columns) == [
        "id_pedido", "data_pedido", "id_cliente", "id_produto",
        "quantidade", "preco_unitario", "valor_total",
    ]
    assert (result["valor_total"] == result["quantidade"] * result["preco_unitario"]).all()
