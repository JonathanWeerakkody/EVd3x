#!/usr/bin/env python3
"""Run ligand receptor matching for query gene symbols."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.ligand_receptor import cell_cell_communication, ligand_receptor_matches


def main() -> None:
    parser = argparse.ArgumentParser(description="Ligand receptor analysis")
    parser.add_argument("symbols", nargs="*", help="Gene symbols for match mode")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--source-cell", default="", help="Run communication mode from this cell type")
    parser.add_argument("--target-cell", default="", help="Run communication mode to this cell type")
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    lr_pairs = store.read("ligand_receptor_pairs_full")
    if args.source_cell and args.target_cell:
        result = cell_cell_communication(lr_pairs, store.read("cell_specificity_unified"), args.source_cell, args.target_cell)
    else:
        result = ligand_receptor_matches(lr_pairs, args.symbols)
    print(result.head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
