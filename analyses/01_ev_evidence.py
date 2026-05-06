#!/usr/bin/env python3
"""Run EV evidence lookup for one or more canonical molecule IDs."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.ev_evidence import ev_evidence_for_molecules, join_publication_details, score_ev_evidence, summarize_ev_evidence


def main() -> None:
    parser = argparse.ArgumentParser(description="EV evidence analysis")
    parser.add_argument("molecule_ids", nargs="+", help="Canonical IDs, for example P49768 or ENSG00000080815")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--details", action="store_true", help="Print row-level evidence with publication metadata")
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    ev_rows = ev_evidence_for_molecules(store.read("ev_evidence"), args.molecule_ids)
    if args.details:
        ev_rows = join_publication_details(ev_rows, store.read("publication_details"))
        print(ev_rows.head(50).to_string(index=False))
    else:
        print(summarize_ev_evidence(ev_rows).to_string(index=False))
        print("\nScored summary")
        print(score_ev_evidence(ev_rows).to_string(index=False))


if __name__ == "__main__":
    main()
