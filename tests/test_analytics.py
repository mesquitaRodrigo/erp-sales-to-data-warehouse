"""Rule-based tests for the analytics SQL in sql/analytics/.

The queries run with DuckDB over the curated Parquet files built
from the synthetic raw data. Assertions compare each metric with
the same metric computed directly from fato_vendas, so they hold
for any dataset.
"""

from pathlib import Path

import duckdb
import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_sql(name, workspace):
    sql = (REPO_ROOT / "sql" / "analytics" / name).read_text()
    return duckdb.connect().execute(sql).fetchdf()


def test_receita_total_matches_fato_sum(curated, workspace):
    result = run_sql("receita_total.sql", workspace)
    assert list(result.columns) == ["receita_total"]
    assert result["receita_total"].iloc[0] == curated["fato_vendas"]["valor_total"].sum()


def test_ticket_medio_is_per_order_not_per_item(curated, workspace):
    """Ticket médio averages the total per order, not per item line."""
    result = run_sql("ticket_medio.sql", workspace)
    fato = curated["fato_vendas"]
    per_order = fato.groupby("id_pedido")["valor_total"].sum()
    assert result["ticket_medio"].iloc[0] == per_order.mean()
    assert result["total_pedidos"].iloc[0] == fato["id_pedido"].nunique()
    assert result["receita_total"].iloc[0] == fato["valor_total"].sum()
    # In the synthetic data the two means differ, so this also guards
    # against the old per-item-line average coming back.
    per_item_mean = fato["valor_total"].mean()
    assert result["ticket_medio"].iloc[0] != per_item_mean


def test_receita_por_produto_matches_fato(curated, workspace):
    result = run_sql("receita_por_produto.sql", workspace)
    expected = (
        curated["fato_vendas"]
        .merge(curated["dim_produto"], on="id_produto")
        .groupby("nome")["valor_total"]
        .sum()
    )
    got = dict(zip(result["produto"], result["receita_total"]))
    assert got == {name: value for name, value in expected.items()}


def test_top_produtos_matches_fato(curated, workspace):
    result = run_sql("top_produtos.sql", workspace)
    expected = (
        curated["fato_vendas"]
        .merge(curated["dim_produto"], on="id_produto")
        .groupby("nome")["quantidade"]
        .sum()
        .sort_values(ascending=False)
    )
    assert list(result["produto"]) == list(expected.index)
    assert list(result["quantidade_total"]) == list(expected.values)


def test_receita_por_cliente_matches_fato(curated, workspace):
    result = run_sql("receita_por_cliente.sql", workspace)
    expected = (
        curated["fato_vendas"]
        .merge(curated["dim_cliente"], on="id_cliente")
        .groupby("nome")["valor_total"]
        .sum()
    )
    got = dict(zip(result["cliente"], result["receita_total"]))
    assert got == {name: value for name, value in expected.items()}


def test_ticket_mediana_is_median_of_per_order_totals(curated, workspace):
    """Ticket mediana is the median of per-order totals, not the mean."""
    result = run_sql("ticket_mediana.sql", workspace)
    fato = curated["fato_vendas"]
    per_order = fato.groupby("id_pedido")["valor_total"].sum()
    assert result["ticket_mediana"].iloc[0] == per_order.median()
    assert result["total_pedidos"].iloc[0] == fato["id_pedido"].nunique()
    assert result["receita_total"].iloc[0] == fato["valor_total"].sum()
    # In the synthetic data the median (600) differs from the mean
    # (2300), so a mean-based query would fail this test.
    assert result["ticket_mediana"].iloc[0] != per_order.mean()


def test_receita_diaria_matches_fato(curated, workspace):
    result = run_sql("receita_diaria.sql", workspace)
    fato = curated["fato_vendas"]
    assert result["receita_total"].sum() == fato["valor_total"].sum()
    # One row per distinct order date.
    assert len(result) == fato["data_pedido"].nunique()
    expected = (
        fato.groupby("data_pedido")
        .agg(receita_total=("valor_total", "sum"),
             total_pedidos=("id_pedido", "nunique"))
        .reset_index()
    )
    got = result.set_index("data").sort_index()
    want = expected.set_index("data_pedido").sort_index()
    assert list(got["receita_total"]) == list(want["receita_total"])
    assert list(got["total_pedidos"]) == list(want["total_pedidos"])
    # Mean daily revenue is the total divided by the number of days.
    assert result["receita_total"].mean() == fato["valor_total"].sum() / len(result)


def test_concentracao_produto_matches_fato(curated, workspace):
    result = run_sql("concentracao_produto.sql", workspace)
    fato = curated["fato_vendas"]
    total = fato["valor_total"].sum()
    expected = (
        fato.merge(curated["dim_produto"], on="id_produto")
        .groupby("nome")["valor_total"]
        .sum()
        .sort_values(ascending=False)
    )
    # Ordered by revenue, descending.
    assert list(result["produto"]) == list(expected.index)
    assert list(result["receita_total"]) == list(expected.values)
    # Shares sum to 1 and the cumulative share ends at 1.
    assert result["participacao"].sum() == pytest.approx(1.0)
    assert result["participacao_acumulada"].iloc[-1] == pytest.approx(1.0)
    assert list(result["participacao"]) == [v / total for v in expected.values]
    # Cumulative share is non-decreasing.
    assert result["participacao_acumulada"].is_monotonic_increasing
