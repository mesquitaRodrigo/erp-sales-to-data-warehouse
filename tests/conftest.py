"""Shared fixtures for the pytest suite.

The tests are rule-based, not count-based: they use a small synthetic
dataset (3 clients, 3 products, 3 orders, 5 items, one of them orphan)
in a temporary directory, so they pass for any dataset size and fail
when a transformation rule breaks, not when a count changes.

The per-order totals are 6100, 600 and 200, so the median (600)
differs from the mean (2300).
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(REPO_ROOT / "etl" / "transform"))


@pytest.fixture()
def workspace(tmp_path, monkeypatch):
    """Temporary workspace with synthetic raw Parquet files.

    The data deliberately differs from the seed data (different counts
    and values) so the tests cannot pass by hardcoding seed totals.
    Per-order totals are 6100, 600 and 200.
    """
    monkeypatch.chdir(tmp_path)
    raw_dir = tmp_path / "data" / "raw"
    raw_dir.mkdir(parents=True)

    pd.DataFrame(
        [
            {"id_cliente": 1, "nome": "Ana", "cidade": "São Paulo"},
            {"id_cliente": 2, "nome": "Bruno", "cidade": "Rio de Janeiro"},
            {"id_cliente": 3, "nome": "Carla", "cidade": "Belo Horizonte"},
        ]
    ).to_parquet(raw_dir / "clientes.parquet", index=False)

    pd.DataFrame(
        [
            {"id_produto": 1, "nome": "Notebook", "categoria": "Eletrônicos", "preco": 3000.00},
            {"id_produto": 2, "nome": "Mouse", "categoria": "Acessórios", "preco": 100.00},
            {"id_produto": 3, "nome": "Teclado", "categoria": "Acessórios", "preco": 200.00},
        ]
    ).to_parquet(raw_dir / "produtos.parquet", index=False)

    pd.DataFrame(
        [
            {"id_pedido": 1, "id_cliente": 1, "data_pedido": "2024-01-10"},
            {"id_pedido": 2, "id_cliente": 2, "data_pedido": "2024-01-11"},
            {"id_pedido": 3, "id_cliente": 1, "data_pedido": "2024-02-01"},
        ]
    ).to_parquet(raw_dir / "pedidos.parquet", index=False)

    pd.DataFrame(
        [
            {"id_item": 1, "id_pedido": 1, "id_produto": 1, "quantidade": 2, "preco_unitario": 3000.00},
            {"id_item": 2, "id_pedido": 1, "id_produto": 2, "quantidade": 1, "preco_unitario": 100.00},
            {"id_item": 3, "id_pedido": 2, "id_produto": 3, "quantidade": 3, "preco_unitario": 200.00},
            # Orphan item: pedido 99 does not exist, the inner join must drop it.
            {"id_item": 4, "id_pedido": 3, "id_produto": 3, "quantidade": 1, "preco_unitario": 200.00},
            {"id_item": 5, "id_pedido": 99, "id_produto": 1, "quantidade": 1, "preco_unitario": 3000.00},
        ]
    ).to_parquet(raw_dir / "itens_pedido.parquet", index=False)

    return tmp_path


@pytest.fixture()
def curated(workspace):
    """Curated Layer built from the synthetic raw data."""
    import build_curated_layer as curated_layer

    return {
        "dim_cliente": curated_layer.create_dim_cliente(),
        "dim_produto": curated_layer.create_dim_produto(),
        "dim_data": curated_layer.create_dim_data(),
        "fato_vendas": curated_layer.create_fato_vendas(),
    }


@pytest.fixture()
def raw(workspace):
    """Synthetic raw DataFrames, as written to data/raw."""
    raw_dir = workspace / "data" / "raw"
    return {
        name: pd.read_parquet(raw_dir / f"{name}.parquet")
        for name in ("clientes", "produtos", "pedidos", "itens_pedido")
    }
