"""
Compatibility shim for fato_vendas.

Canonical implementation: etl/transform/build_curated_layer.py
(create_fato_vendas), used by run_pipeline.py. This module only
re-exports it so old entry points keep working, with a single
fato_vendas model for the whole project:

    id_pedido, data_pedido, id_cliente, id_produto,
    quantidade, preco_unitario, valor_total

valor_total = quantidade * preco_unitario. There is no `status`,
`subtotal` or `extract_timestamp` column in the raw ERP data
(see sql/ddl/create_erp_schema.sql), so the old implementation
in this file could not run against the real raw layer.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from build_curated_layer import create_fato_vendas


def criar_fato_vendas():
    """Create fato_vendas in the Curated Layer (canonical model)."""
    return create_fato_vendas()


if __name__ == "__main__":
    criar_fato_vendas()
