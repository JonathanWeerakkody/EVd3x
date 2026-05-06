#!/usr/bin/env python3
"""Run cell specificity ranking for query genes."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.cell_specificity import cell_rows_for_genes, rank_cell_specificity


def main() -> None:
    parser = argparse.ArgumentParser(description="Cell specificity analysis")
    parser.add_argument("gene_ids", nargs="+", help="Ensembl gene IDs")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    rows = cell_rows_for_genes(store.read("cell_specificity_unified"), args.gene_ids)
    print(rank_cell_specificity(rows).head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
