#!/usr/bin/env python3
"""Document and validate EVd3x curated table recipes.

This script reads the public data_source_inventory.json and optionally checks a
local directory of Parquet tables. It is meant for the paper transparency repo,
not the hosted application.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

CANONICAL_EXCLUDE = {"mirna_annotation_cache"}


def load_inventory(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def canonical_datasets(inventory: dict) -> list[dict]:
    return [d for d in inventory.get("datasets", []) if d.get("dataset_id") not in CANONICAL_EXCLUDE]


def inventory_summary(inventory: dict) -> pd.DataFrame:
    rows = []
    for dataset in canonical_datasets(inventory):
        rows.append(
            {
                "dataset_id": dataset.get("dataset_id"),
                "parquet_file": dataset.get("parquet_file"),
                "inventory_rows": dataset.get("row_count"),
                "columns": ";".join(dataset.get("columns", [])),
                "upstream_sources": ";".join(dataset.get("upstream_sources", [])),
                "processing_scripts": ";".join(dataset.get("processing_scripts", [])),
                "where_used": ";".join(dataset.get("where_used", [])),
            }
        )
    return pd.DataFrame(rows)


def validate_parquet_schemas(inventory: dict, parquet_dir: Path) -> pd.DataFrame:
    rows = []
    for dataset in canonical_datasets(inventory):
        file_name = dataset.get("parquet_file", "")
        expected = set(dataset.get("columns", []))
        path = parquet_dir / file_name
        if not path.exists():
            rows.append(
                {
                    "dataset_id": dataset.get("dataset_id"),
                    "parquet_file": file_name,
                    "exists": False,
                    "row_count": None,
                    "missing_columns": ";".join(sorted(expected)),
                    "extra_columns": "",
                }
            )
            continue
        table = pd.read_parquet(path)
        actual = set(table.columns)
        rows.append(
            {
                "dataset_id": dataset.get("dataset_id"),
                "parquet_file": file_name,
                "exists": True,
                "row_count": len(table),
                "missing_columns": ";".join(sorted(expected - actual)),
                "extra_columns": ";".join(sorted(actual - expected)),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize EVd3x curated table recipes.")
    parser.add_argument("--inventory", default="data/data_source_inventory.json")
    parser.add_argument("--parquet-dir", default="")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    inventory = load_inventory(Path(args.inventory))
    summary = inventory_summary(inventory)
    print(f"Source families: {len(inventory.get('source_families', []))}")
    print(f"Canonical curated tables: {len(summary)}")
    print(summary[["dataset_id", "parquet_file", "inventory_rows"]].to_string(index=False))

    if args.out:
        summary.to_csv(args.out, sep="\t", index=False)

    if args.parquet_dir:
        validation = validate_parquet_schemas(inventory, Path(args.parquet_dir))
        print("\nSchema validation:")
        print(validation.to_string(index=False))


if __name__ == "__main__":
    main()
