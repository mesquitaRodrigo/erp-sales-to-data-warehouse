"""
Compatibility shim for dim_cliente.

Canonical implementation: etl/transform/build_curated_layer.py
(create_dim_cliente), used by run_pipeline.py. This module only
re-exports it so old entry points keep working, with a single
dim_cliente model for the whole project:

    id_cliente, nome, cidade

There is no `id`, `email`, `telefone`, `data_cadastro`, `ativo`
or `extract_timestamp` column in the raw ERP data
(see sql/ddl/create_erp_schema.sql), so the old implementation
in this file could not run against the real raw layer.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from build_curated_layer import create_dim_cliente


def criar_dim_cliente():
    """Create dim_cliente in the Curated Layer (canonical model)."""
    return create_dim_cliente()


if __name__ == "__main__":
    criar_dim_cliente()
