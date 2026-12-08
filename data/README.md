# Data Directory

Source inventory and table manifest for the EVd3x release. The 17 canonical Parquet tables are not distributed with this repository because upstream terms apply.

## Included files

- `data_source_inventory.json`: machine readable inventory of upstream public sources and canonical tables.
- `tables/`: empty; place a local table snapshot here to run the analyses.
- `local_table_manifest.tsv`: row counts and schema check of the release tables.

## Validate a local table snapshot

From the repository root:

```bash
pip install -e .
evd3x validate --tables-dir data/tables
evd3x manifest --tables-dir data/tables --out data/local_table_manifest.tsv
```

## Licensing note

The EVd3x tables are curated, normalized tables derived from public resources. Upstream source terms still matter, especially for redistribution and commercial use. Review `docs/license_and_terms.md` before mirroring or republishing the data elsewhere.
