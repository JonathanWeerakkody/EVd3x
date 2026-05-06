"""Local loading and validation helpers for uploaded EVd3x tables."""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Iterable

import pandas as pd
import pyarrow.parquet as pq

from .table_registry import TableSpec, load_table_specs


class EVd3xDataStore:
    """Read the 17 canonical EVd3x Parquet tables from a local directory.

    Parameters
    ----------
    tables_dir:
        Directory that contains files such as ``genes.parquet`` and
        ``ev_evidence.parquet``. The public repo uses ``data/tables``.
    schema_path:
        Optional path to ``schemas/canonical_tables.json``.
    """

    def __init__(self, tables_dir: str | Path = "data/tables", schema_path: str | Path | None = None) -> None:
        self.tables_dir = Path(tables_dir)
        self.specs = load_table_specs(schema_path) if schema_path else load_table_specs()

    def path_for(self, dataset_id: str) -> Path:
        """Return the expected path for a dataset_id."""
        return self.tables_dir / self.specs[dataset_id].parquet_file

    def read(self, dataset_id: str, columns: Iterable[str] | None = None) -> pd.DataFrame:
        """Read one canonical table by dataset_id."""
        path = self.path_for(dataset_id)
        if not path.exists():
            raise FileNotFoundError(f"Missing table for {dataset_id}: {path}")
        return pd.read_parquet(path, columns=list(columns) if columns else None)

    def available_tables(self) -> list[str]:
        """Return dataset IDs whose expected Parquet files exist locally."""
        return [dataset_id for dataset_id in self.specs if self.path_for(dataset_id).exists()]

    def missing_tables(self) -> list[str]:
        """Return dataset IDs whose expected Parquet files are not present."""
        return [dataset_id for dataset_id in self.specs if not self.path_for(dataset_id).exists()]

    def validate(self, row_tolerance: float | None = 0.02) -> pd.DataFrame:
        """Validate existence, columns, and row counts for all canonical tables.

        ``row_tolerance`` is fractional. The default 2 percent tolerance is useful
        when a refreshed public source changes slightly. Set to ``None`` to skip
        row-count status checks while still checking schemas.
        """
        rows: list[dict[str, object]] = []
        for spec in self.specs.values():
            rows.append(validate_one_table(spec, self.path_for(spec.dataset_id), row_tolerance=row_tolerance))
        return pd.DataFrame(rows)


def validate_one_table(spec: TableSpec, path: Path, row_tolerance: float | None = 0.02) -> dict[str, object]:
    """Validate one Parquet table against its registry spec."""
    expected = set(spec.column_names)
    row = {
        "dataset_id": spec.dataset_id,
        "parquet_file": spec.parquet_file,
        "path": str(path),
        "exists": path.exists(),
        "row_count": None,
        "expected_rows": spec.expected_rows,
        "missing_columns": ";".join(spec.column_names),
        "extra_columns": "",
        "status": "missing",
    }
    if not path.exists():
        return row

    parquet_file = pq.ParquetFile(path)
    actual = set(parquet_file.schema_arrow.names)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    row_count = parquet_file.metadata.num_rows
    row.update(
        {
            "row_count": row_count,
            "missing_columns": ";".join(missing),
            "extra_columns": ";".join(extra),
        }
    )

    schema_ok = not missing
    rows_ok = True
    if row_tolerance is not None and spec.expected_rows is not None:
        lower = int(spec.expected_rows * (1 - row_tolerance))
        upper = int(spec.expected_rows * (1 + row_tolerance))
        rows_ok = lower <= row_count <= upper

    if schema_ok and rows_ok:
        row["status"] = "ok"
    elif schema_ok:
        row["status"] = "row_count_changed"
    else:
        row["status"] = "schema_mismatch"
    return row


def table_manifest(store: EVd3xDataStore) -> pd.DataFrame:
    """Build a compact manifest for uploaded local tables."""
    validation = store.validate(row_tolerance=None)
    specs = {dataset_id: asdict(spec) for dataset_id, spec in store.specs.items()}
    validation["upstream_sources"] = validation["dataset_id"].map(
        lambda dataset_id: ";".join(specs[dataset_id]["upstream_sources"])
    )
    validation["where_used"] = validation["dataset_id"].map(
        lambda dataset_id: ";".join(specs[dataset_id]["where_used"])
    )
    return validation
