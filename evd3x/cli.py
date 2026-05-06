"""Command line tools for the public EVd3x repository."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .io import EVd3xDataStore, table_manifest
from .table_registry import load_table_specs


def cmd_list_tables(args: argparse.Namespace) -> int:
    specs = load_table_specs(args.schema)
    for index, spec in enumerate(specs.values(), start=1):
        print(f"{index:02d}\t{spec.dataset_id}\t{spec.parquet_file}\t{spec.expected_rows}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    store = EVd3xDataStore(args.tables_dir, args.schema)
    validation = store.validate(row_tolerance=args.row_tolerance)
    print(validation[["dataset_id", "parquet_file", "exists", "row_count", "status", "missing_columns", "extra_columns"]].to_string(index=False))
    bad = validation[~validation["status"].isin(["ok", "row_count_changed"])]
    if args.strict_rows:
        bad = validation[validation["status"] != "ok"]
    return 1 if len(bad) else 0


def cmd_manifest(args: argparse.Namespace) -> int:
    store = EVd3xDataStore(args.tables_dir, args.schema)
    manifest = table_manifest(store)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    manifest.to_csv(out, sep="\t", index=False)
    print(f"Wrote {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="evd3x", description="EVd3x local table utilities")
    parser.add_argument("--schema", default="schemas/canonical_tables.json", help="Path to canonical table schema JSON")
    sub = parser.add_subparsers(dest="command", required=True)

    list_tables = sub.add_parser("list-tables", help="List the 17 canonical tables")
    list_tables.set_defaults(func=cmd_list_tables)

    validate = sub.add_parser("validate", help="Validate uploaded Parquet tables")
    validate.add_argument("--tables-dir", default="data/tables", help="Directory containing the 17 Parquet files")
    validate.add_argument("--row-tolerance", type=float, default=0.02, help="Allowed fractional row-count change")
    validate.add_argument("--strict-rows", action="store_true", help="Fail on row-count drift, not only missing/schema errors")
    validate.set_defaults(func=cmd_validate)

    manifest = sub.add_parser("manifest", help="Write a TSV manifest for uploaded tables")
    manifest.add_argument("--tables-dir", default="data/tables")
    manifest.add_argument("--out", default="data/local_table_manifest.tsv")
    manifest.set_defaults(func=cmd_manifest)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
