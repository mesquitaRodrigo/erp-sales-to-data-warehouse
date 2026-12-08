"""
Compatibility shim for dim_produto.

Canonical implementation: etl/transform/build_curated_layer.py
(create_dim_produto), used by run_pipeline.py. This module only
re-exports it so old entry points keep working, with a single
dim_produto model for the whole project:

    id_produto, nome, categoria, preco

There is no `estoque`, `data_cadastro`, `ativo` or
`extract_timestamp` column in the raw ERP data
(see sql/ddl/create_erp_schema.sql), so the old implementation
in this file could not run against the real raw layer.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from build_curated_layer import create_dim_produto


def criar_dim_produto():
    """Create dim_produto in the Curated Layer (canonical model)."""
    return create_dim_produto()


if __name__ == "__main__":
    criar_dim_produto()
