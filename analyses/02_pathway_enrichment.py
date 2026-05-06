#!/usr/bin/env python3
"""Run pathway enrichment for a list of Ensembl gene IDs."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.pathway import pathway_enrichment


def main() -> None:
    parser = argparse.ArgumentParser(description="Pathway enrichment analysis")
    parser.add_argument("gene_ids", nargs="+", help="Ensembl gene IDs")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--min-overlap", type=int, default=2)
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    result = pathway_enrichment(store.read("gene_pathways"), args.gene_ids, min_overlap=args.min_overlap)
    print(result.head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
