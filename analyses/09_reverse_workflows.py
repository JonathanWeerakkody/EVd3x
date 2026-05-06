#!/usr/bin/env python3
"""Run reverse disease, EV evidence, or communication workflows."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.reverse import reverse_cell_communication, reverse_disease, reverse_evidence_by_context


def main() -> None:
    parser = argparse.ArgumentParser(description="Reverse EVd3x workflows")
    parser.add_argument("query", nargs="+", help="Disease name, EV context term, or source/target cell types")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--mode", choices=["disease", "evidence", "communication"], default="disease")
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    if args.mode == "disease":
        result = reverse_disease(store.read("gene_disease_associations"), " ".join(args.query))
    elif args.mode == "evidence":
        result = reverse_evidence_by_context(store.read("ev_evidence"), " ".join(args.query))
    else:
        if len(args.query) < 2:
            raise SystemExit("communication mode needs source and target cell names")
        result = reverse_cell_communication(
            store.read("ligand_receptor_pairs_full"),
            store.read("cell_specificity_unified"),
            args.query[0],
            args.query[1],
        )
    print(result.head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
