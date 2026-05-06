#!/usr/bin/env python3
"""Run disease context or collective disease analysis."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.disease import collective_disease_analysis, disease_context, summarize_disease_evidence


def main() -> None:
    parser = argparse.ArgumentParser(description="Disease analysis")
    parser.add_argument("query", nargs="+", help="Disease query or Ensembl gene IDs")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--mode", choices=["disease", "genes"], default="disease")
    parser.add_argument("--score-floor", type=float, default=0.3)
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    disease = store.read("gene_disease_associations")
    if args.mode == "disease":
        rows = disease_context(disease, " ".join(args.query), score_floor=args.score_floor)
        print(summarize_disease_evidence(rows).head(args.top).to_string(index=False))
    else:
        print(collective_disease_analysis(disease, args.query).head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
