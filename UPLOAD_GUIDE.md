# Upload Guide for the 17 EVd3x Tables

The repository now includes the 17 canonical Parquet tables in `data/tables/`. This guide is for refreshing, replacing, or releasing those tables.

## Refresh checklist

From the repo root:

```bash
mkdir -p data/tables
cp /path/to/refreshed/*.parquet data/tables/
pip install -e .
evd3x validate --tables-dir data/tables
evd3x manifest --tables-dir data/tables --out data/local_table_manifest.tsv
```

The validator checks:

- all 17 expected file names are present
- required columns are present
- unexpected extra columns are reported
- row counts are close to the documented release counts

## Canonical file names

The validator uses `schemas/canonical_tables.json` as the contract. Do not rename files unless you also update that schema and the table documentation.

## GitHub size note

The largest table is `string_interactions.parquet`, about 96 MB in this release, which is under GitHub's hard 100 MB per-file limit but close enough that future releases may need Git LFS or GitHub Release assets. If the STRING table grows, use:

```bash
git lfs install
git lfs track "data/tables/*.parquet"
git add .gitattributes data/tables/*.parquet
```

## Licensing note

The files are curated EVd3x tables derived from public resources. Review `docs/license_and_terms.md` before mirroring, redistributing, or using the data commercially.
