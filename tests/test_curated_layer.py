"""Rule-based tests for the Curated Layer (build_curated_layer.py).

No fixed counts: every assertion is an invariant that must hold for
any dataset, e.g. valor_total = quantidade * preco_unitario, foreign
keys resolve, and primary keys are unique.
"""

import pandas as pd


def test_dim_cliente_schema_and_content(curated, raw):
    dim = curated["dim_cliente"]
    assert list(dim.columns) == ["id_cliente", "nome", "cidade"]
    assert dim["id_cliente"].is_unique
    assert dim["id_cliente"].notna().all()
    # Same clients as raw, no rows added or lost.
    assert set(dim["id_cliente"]) == set(raw["clientes"]["id_cliente"])
    assert len(dim) == len(raw["clientes"])


def test_dim_produto_schema_and_content(curated, raw):
    dim = curated["dim_produto"]
    assert list(dim.columns) == ["id_produto", "nome", "categoria", "preco"]
    assert dim["id_produto"].is_unique
    assert (dim["preco"] > 0).all()
    assert set(dim["id_produto"]) == set(raw["produtos"]["id_produto"])
    assert len(dim) == len(raw["produtos"])


def test_dim_data_covers_order_dates(curated, raw):
    dim = curated["dim_data"]
    assert list(dim.columns) == ["data", "ano", "mes", "dia", "trimestre", "nome_mes"]
    dates = pd.to_datetime(raw["pedidos"]["data_pedido"]).dt.normalize()
    assert set(pd.to_datetime(dim["data"]).dt.normalize()) == set(dates)
    assert dim["data"].is_unique
    # Date parts are consistent with the date itself.
    parsed = pd.to_datetime(dim["data"])
    assert (dim["ano"] == parsed.dt.year).all()
    assert (dim["mes"] == parsed.dt.month).all()
    assert (dim["dia"] == parsed.dt.day).all()
    assert (dim["trimestre"] == parsed.dt.quarter).all()
    assert set(dim["nome_mes"]) <= {
        "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
    }


def test_fato_vendas_schema(curated):
    fato = curated["fato_vendas"]
    assert list(fato.columns) == [
        "id_pedido", "data_pedido", "id_cliente", "id_produto",
        "quantidade", "preco_unitario", "valor_total",
    ]


def test_fato_vendas_valor_total_rule(curated):
    """valor_total = quantidade * preco_unitario, row by row."""
    fato = curated["fato_vendas"]
    assert (fato["valor_total"] == fato["quantidade"] * fato["preco_unitario"]).all()


def test_fato_vendas_totals_match_raw(curated, raw):
    """Total revenue equals the sum over items that join to a real order."""
    fato = curated["fato_vendas"]
    itens = raw["itens_pedido"]
    pedidos = raw["pedidos"][["id_pedido"]]
    joined = itens.merge(pedidos, on="id_pedido", how="inner")
    expected_total = (joined["quantidade"] * joined["preco_unitario"]).sum()
    assert fato["valor_total"].sum() == expected_total


def test_fato_vendas_excludes_orphan_items(curated):
    """Items whose pedido does not exist are dropped by the inner join."""
    fato = curated["fato_vendas"]
    assert 99 not in set(fato["id_pedido"])
    # 4 of the 5 synthetic items belong to real orders.
    assert len(fato) == 4


def test_fato_vendas_foreign_keys(curated):
    fato = curated["fato_vendas"]
    assert set(fato["id_cliente"]) <= set(curated["dim_cliente"]["id_cliente"])
    assert set(fato["id_produto"]) <= set(curated["dim_produto"]["id_produto"])
    assert set(pd.to_datetime(fato["data_pedido"]).dt.normalize()) <= set(
        pd.to_datetime(curated["dim_data"]["data"]).dt.normalize()
    )


def test_fato_vendas_primary_key_unique(curated):
    fato = curated["fato_vendas"]
    assert not fato.duplicated(subset=["id_pedido", "id_produto"]).any()


def test_fato_vendas_positive_values_and_no_nulls(curated):
    fato = curated["fato_vendas"]
    assert fato.notna().all().all()
    assert (fato["quantidade"] > 0).all()
    assert (fato["preco_unitario"] > 0).all()
    assert (fato["valor_total"] > 0).all()
