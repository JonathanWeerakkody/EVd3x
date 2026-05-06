"""Reference Python utilities for the public EVd3x repository.

The package is intentionally lightweight. It validates uploaded canonical tables,
loads them from a local directory, and exposes transparent analysis helpers that
mirror the scientific logic documented in the repository.
"""

from .table_registry import TableSpec, load_table_specs
from .io import EVd3xDataStore

__all__ = ["EVd3xDataStore", "TableSpec", "load_table_specs"]
