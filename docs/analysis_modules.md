# Analysis Modules — Quick Reference

This is a compact reference. The full description, with formulas and endpoint mappings, is in [`ANALYSIS_MODULES.md`](../ANALYSIS_MODULES.md). The script `scripts/evd3x_analysis_modules.py` contains compact, standalone implementations.

## EV evidence

Filters `ev_evidence` by canonical molecule IDs and preserves provenance columns.

## Pathway enrichment

Runs hypergeometric over-representation testing and Benjamini-Hochberg correction over pathway memberships.

## Disease grouping

Groups disease rows by `Disease_ID` where available and summarizes molecule support, source support, score, and evidence type.

## Cell specificity

Ranks cell types using expression and marker support. Scores are prioritization metrics and do not prove EV source cell.

## Ligand-receptor

Filters ligand-receptor pairs where query genes appear as ligand or receptor and summarizes partner counts.

## PPI

Filters STRING interactions by `combined_score`, using 700 as the high-confidence default threshold.

## Bridge evidence

Combines evidence count, source breadth, direct overlap, and PPI support into a hypothesis-generation score.
