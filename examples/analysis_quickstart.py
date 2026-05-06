#!/usr/bin/env python3
"""Minimal local analysis example for uploaded EVd3x tables."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evd3x import EVd3xDataStore
from evd3x.analysis import ev_evidence_for_molecules, pathway_enrichment, summarize_ev_evidence


def main() -> None:
    store = EVd3xDataStore("data/tables")
    print("Available tables:", ", ".join(store.available_tables()))
    print("Missing tables:", ", ".join(store.missing_tables()))

    if "ev_evidence" in store.available_tables():
        ev = store.read("ev_evidence")
        psen1_ev = ev_evidence_for_molecules(ev, ["P49768", "ENSG00000080815"])
        print("\nEV evidence summary")
        print(summarize_ev_evidence(psen1_ev).head(10).to_string(index=False))

    if "gene_pathways" in store.available_tables():
        pathways = store.read("gene_pathways")
        query = ["ENSG00000080815", "ENSG00000142192", "ENSG00000130203"]
        enriched = pathway_enrichment(pathways, query, min_overlap=1)
        print("\nPathway enrichment")
        print(enriched.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
