# Data Directory

This directory contains the EVd3x data release material included with the public repository.

## Included files

- `data_source_inventory.json`: machine readable inventory of upstream public sources and canonical tables.
- `tables/`: the 17 canonical EVd3x Parquet tables.
- `local_table_manifest.tsv`: validation manifest generated from the included Parquet files.

## Validate the included tables

From the repository root:

```bash
pip install -e .
evd3x validate --tables-dir data/tables
evd3x manifest --tables-dir data/tables --out data/local_table_manifest.tsv
```

## Licensing note

These Parquet files are curated, normalized EVd3x tables derived from public resources. Upstream source terms still matter, especially for redistribution and commercial use. Review `docs/license_and_terms.md` before mirroring or republishing the data elsewhere.
