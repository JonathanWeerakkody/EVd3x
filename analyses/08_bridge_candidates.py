#!/usr/bin/env python3
"""Run miRNA target bridge ranking."""
from __future__ import annotations

import argparse
import _bootstrap  # noqa: F401
from evd3x import EVd3xDataStore
from evd3x.analysis.bridge import rank_bridge_candidates
from evd3x.analysis.mirna_targets import summarize_target_support, targets_for_mirnas


def main() -> None:
    parser = argparse.ArgumentParser(description="Bridge candidate analysis")
    parser.add_argument("mirna_ids", nargs="+", help="miRBase IDs")
    parser.add_argument("--tables-dir", default="data/tables")
    parser.add_argument("--min-confidence", type=float, default=0.0)
    parser.add_argument("--top", type=int, default=25)
    args = parser.parse_args()

    store = EVd3xDataStore(args.tables_dir)
    target_rows = targets_for_mirnas(store.read("miRNA_targets_scored"), args.mirna_ids, args.min_confidence)
    print(rank_bridge_candidates(summarize_target_support(target_rows)).head(args.top).to_string(index=False))


if __name__ == "__main__":
    main()
