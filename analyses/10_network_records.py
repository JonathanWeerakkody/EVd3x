#!/usr/bin/env python3
"""Build simple node and edge records for a miRNA target network."""
from __future__ import annotations

import argparse
import json
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.mirna_targets import targets_for_mirnas
from evd3x.analysis.network import cytoscape_records, mirna_target_edges, molecule_nodes


def main() -> None:
    parser = argparse.ArgumentParser(description="Network record helper")
    parser.add_argument("mirna_ids", nargs="+", help="miRBase IDs")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--min-confidence", type=float, default=0.7)
    parser.add_argument("--top-edges", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    target_rows = targets_for_mirnas(store.read("miRNA_targets_scored"), args.mirna_ids, args.min_confidence).head(args.top_edges)
    edges = mirna_target_edges(target_rows, args.min_confidence)
    ids = set(edges["source"]) | set(edges["target"])
    nodes = molecule_nodes(store.read("molecule_summary_data"), ids)
    print(json.dumps(cytoscape_records(nodes, edges), indent=2))


if __name__ == "__main__":
    main()
