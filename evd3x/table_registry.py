"""Canonical table registry for EVd3x."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


DEFAULT_SCHEMA_PATH = Path(__file__).resolve().parents[1] / "schemas" / "canonical_tables.json"


@dataclass(frozen=True)
class ColumnSpec:
    """Expected column definition from the schema contract."""

    name: str
    type: str = "unknown"
    nullable: bool = True


@dataclass(frozen=True)
class TableSpec:
    """Expected canonical table metadata."""

    dataset_id: str
    parquet_file: str
    expected_rows: int | None
    expected_columns: int
    columns: tuple[ColumnSpec, ...]
    primary_or_join_keys: tuple[str, ...]
    upstream_sources: tuple[str, ...]
    where_used: tuple[str, ...]

    @property
    def column_names(self) -> tuple[str, ...]:
        return tuple(column.name for column in self.columns)


def _table_from_dict(item: dict[str, Any]) -> TableSpec:
    return TableSpec(
        dataset_id=item["dataset_id"],
        parquet_file=item["parquet_file"],
        expected_rows=item.get("expected_rows"),
        expected_columns=int(item.get("expected_columns", len(item.get("columns", [])))),
        columns=tuple(ColumnSpec(**column) for column in item.get("columns", [])),
        primary_or_join_keys=tuple(item.get("primary_or_join_keys", [])),
        upstream_sources=tuple(item.get("upstream_sources", [])),
        where_used=tuple(item.get("where_used", [])),
    )


def load_table_specs(schema_path: str | Path = DEFAULT_SCHEMA_PATH) -> dict[str, TableSpec]:
    """Load the 17-table schema registry keyed by dataset_id."""
    path = Path(schema_path)
    payload = json.loads(path.read_text(encoding="utf-8"))
    specs = [_table_from_dict(item) for item in payload.get("tables", [])]
    return {spec.dataset_id: spec for spec in specs}


def expected_file_names(schema_path: str | Path = DEFAULT_SCHEMA_PATH) -> list[str]:
    """Return expected Parquet file names in registry order."""
    return [spec.parquet_file for spec in load_table_specs(schema_path).values()]
