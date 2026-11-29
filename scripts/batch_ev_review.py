"""Resolve and summarize large human cargo lists against an EVd3x table snapshot."""
import argparse
from pathlib import Path

import pandas as pd
import pyarrow.dataset as ds

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("data_dir", type=Path, help="Directory containing existing EVd3x Parquet tables")
parser.add_argument("input_csv", type=Path, help="CSV with an identifier column")
parser.add_argument("output_dir", type=Path)
parser.add_argument("--evidence-file", default="ev_evidence_review.parquet",
                    help="Evidence snapshot filename under data_dir")
args = parser.parse_args()

identifiers = pd.read_csv(args.input_csv, dtype=str, keep_default_na=False)
if not {"identifier"}.issubset(identifiers):
    parser.error("Input CSV must have an identifier column.")
genes = pd.read_parquet(args.data_dir / "genes.parquet", columns=["Gene_ID","Gene_Symbol"])
proteins = pd.read_parquet(args.data_dir / "proteins.parquet", columns=["Protein_ID","Corresponding_Gene_ID"])
mirnas = pd.read_parquet(args.data_dir / "miRNAs.parquet", columns=["miRBase_ID","miRNA_Name"])
by_gene = proteins.groupby("Corresponding_Gene_ID").Protein_ID.agg(list).to_dict()
alias: dict[str, set[str]] = {}
for identity in proteins.Protein_ID.dropna():
    alias.setdefault(identity.casefold(), set()).add(identity)
for identity, symbol in genes[["Gene_ID","Gene_Symbol"]].dropna().itertuples(index=False, name=None):
    for key in [identity, symbol]:
        alias.setdefault(key.casefold(), set()).update([identity, *by_gene.get(identity, [])])
for identity, name in mirnas[["miRBase_ID","miRNA_Name"]].dropna().itertuples(index=False, name=None):
    for key in [identity,name]:
        alias.setdefault(key.casefold(), set()).add(identity)
query = pd.DataFrame({
    "input_row": range(1, len(identifiers)+1),
    "identifier": identifiers.identifier,
    "Molecule_Standard_ID": identifiers.identifier.map(lambda v: sorted(alias.get(v.strip().casefold(), ()))),
})
expanded = query.explode("Molecule_Standard_ID")
keys = expanded.Molecule_Standard_ID.dropna().unique().tolist()
table = ds.dataset(args.data_dir / args.evidence_file, format="parquet")
evidence = table.to_table(filter=ds.field("Molecule_Standard_ID").isin(keys)).to_pandas() if keys else table.head(0).to_pandas()
evidence["valid_pmid"] = evidence.PubMed_ID.astype(str).where(evidence.PubMed_ID.astype(str).str.fullmatch(r"[1-9]\d{6,7}"))
merged = expanded.merge(evidence, how="left", on="Molecule_Standard_ID", indicator=True)
summary = (merged.groupby(["input_row","identifier"], sort=True)
           .agg(matched_accessions=("Molecule_Standard_ID","nunique"),
                evidence_rows=("_merge", lambda col: col.eq("both").sum()),
                unique_pubmed_ids=("valid_pmid","nunique"))
           .reset_index())
args.output_dir.mkdir(parents=True,exist_ok=True)
summary.to_csv(args.output_dir / "resolution_and_coverage.csv",index=False)
merged.loc[merged._merge.eq("both")].drop(columns=["_merge","valid_pmid"]).to_csv(args.output_dir / "evidence_rows.csv",index=False)
print(f"Resolved {sum(summary.matched_accessions.gt(0))}/{len(summary)} input rows; {sum(summary.evidence_rows)} matched evidence rows.")
