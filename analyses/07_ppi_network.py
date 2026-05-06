#!/usr/bin/env python3
"""Run STRING PPI filtering or one-hop neighbor expansion."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.ppi import expand_ppi_neighbors, ppi_edges_for_proteins


def main() -> None:
    parser = argparse.ArgumentParser(description="STRING PPI analysis")
    parser.add_argument("ensp_ids", nargs="+", help="Ensembl protein IDs")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--combined-score-min", type=int, default=700)
    parser.add_argument("--neighbors", action="store_true")
    parser.add_argument("--top", type=int, default=50)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    edges = ppi_edges_for_proteins(store.read("string_interactions"), args.ensp_ids, args.combined_score_min)
    result = expand_ppi_neighbors(edges, args.ensp_ids, max_neighbors=args.top) if args.neighbors else edges.head(args.top)
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
