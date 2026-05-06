#!/usr/bin/env python3
"""Run miRNA target expansion and source-label summaries."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.mirna_targets import label_target_evidence, summarize_target_support, targets_for_mirnas, upstream_mirnas_for_genes


def main() -> None:
    parser = argparse.ArgumentParser(description="miRNA target analysis")
    parser.add_argument("ids", nargs="+", help="miRBase IDs for target mode or Ensembl gene IDs for upstream mode")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--mode", choices=["targets", "upstream"], default="targets")
    parser.add_argument("--min-confidence", type=float, default=0.0)
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    targets = store.read("miRNA_targets_scored")
    rows = targets_for_mirnas(targets, args.ids, args.min_confidence) if args.mode == "targets" else upstream_mirnas_for_genes(targets, args.ids, args.min_confidence)
    if args.mode == "targets":
        summary = summarize_target_support(rows)
        if not summary.empty:
            summary["evidence_label"] = summary["source_databases"].map(label_target_evidence)
        print(summary.head(args.top).to_string(index=False))
    else:
        print(rows.sort_values("Confidence_Score", ascending=False).head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
