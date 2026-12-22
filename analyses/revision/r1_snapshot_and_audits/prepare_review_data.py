"""Create current review tables while preserving both archive Parquet files."""
from collections import defaultdict
import argparse
from pathlib import Path
import re

import pandas as pd

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("app", type=Path)
parser.add_argument("pairs", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
db = args.app / "sample_databases"
raw = args.app / "data_sources" / "05_EV_databases"


def clean_key(value):
    value = str(value).replace(".0","") if re.fullmatch(r"\d+\.0", str(value)) else str(value)
    return value.strip().casefold()


def values(column):
    return {str(v).strip() for v in column.dropna() if str(v).strip() not in {"", "-", "N/A"}}


contexts = {}
for db_name, filename in (("Vesiclepedia", "vesiclepedia_experiments.txt"), ("ExoCarta", "exocarta_experiments.txt")):
    d = pd.read_csv(raw / filename, sep="\t", dtype=str, encoding_errors="replace")
    d = d.dropna(subset=["PUBMED ID", "SAMPLE"])
    d["study"] = d["PUBMED ID"].map(clean_key)
    d["label"] = d.SAMPLE.map(clean_key)
    for (study, label), group in d.groupby(["study", "label"], sort=False):
        species = values(group.SPECIES)
        particles = values(group["VESICLE TYPE"]) if "VESICLE TYPE" in group else set()
        contexts[(db_name, study, label)] = species, particles

ev = pd.read_parquet(db / "ev_evidence.parquet")
assert len(ev) == 234090
species_labels, particle_labels, nonhuman = [], [], []
for r in ev.itertuples():
    study, sample = clean_key(r.PubMed_ID), clean_key(r.Sample_Type)
    source_labels = [s.strip() for s in str(r.Source_Database).split(",")]
    annotations = [contexts.get((s, study, sample), (set(), set())) for s in source_labels]
    species = set().union(*(item[0] for item in annotations))
    particles = set().union(*(item[1] for item in annotations))
    complete = bool(annotations) and all(item[0] for item in annotations)
    if not species:
        status = "Unresolved"
    elif len(species) > 1:
        status = "Mixed experiment metadata"
    elif complete:
        status = next(iter(species))
    else:
        status = "Partially resolved"
    species_labels.append(status)
    particle_labels.append("; ".join(sorted(particles)))
    nonhuman.append(bool(complete and species and "Homo sapiens" not in species))

ev["Reported_Species"] = species_labels
ev["Source_Particle_Label"] = particle_labels
exclude = pd.Series(nonhuman, index=ev.index)
assert exclude[ev.Molecule_Standard_ID.eq("P49768") & ev.Sample_Type.eq("Bovine milk")].all()
ev.loc[exclude].to_parquet(args.output / "ev_evidence_nonhuman_review.parquet", index=False)
ev.loc[~exclude].to_parquet(args.output / "ev_evidence_review.parquet", index=False)
print("EV archive rows:", len(ev), "nonhuman-only exclusions:", int(exclude.sum()),
      "species labels in current view:", ev.loc[~exclude, "Reported_Species"].value_counts().head(6).to_dict())

lr = pd.read_parquet(db / "ligand_receptor_pairs_full.parquet")
pair_columns = ["ligand_gene_symbol", "receptor_gene_symbol"]
validated = pd.read_csv(args.pairs, dtype=str).dropna(subset=pair_columns)
clean = validated.drop_duplicates(pair_columns).copy()
reference_pairs = clean[pair_columns]
n_overlap = len(lr.merge(reference_pairs, on=pair_columns, validate="1:1"))
assert n_overlap == 593
assert len(clean) == 670
assert not ((clean.ligand_gene_symbol == "PSEN1") & clean.receptor_gene_symbol.isin(["CTNNB1","NOTCH1","NOTCH2"])).any()
clean["is_directed"] = True
clean["sources"] = "CellPhoneDB"
clean["is_stimulation"] = None
clean["is_inhibition"] = None
clean["references"] = ("CellPhoneDB: " + clean.partner_a + " to " + clean.partner_b +
                       ". Underlying source: " + clean.source.fillna("unreported"))
clean.to_parquet(args.output / "ligand_receptor_pairs_review.parquet", index=False)
clean[pair_columns + ["partner_a","partner_b","source","references"]].to_csv(args.output / "ligand_receptor_review_pairs.csv", index=False)
print("Legacy interactions:", len(lr), "overlap:", n_overlap, "curated review rows:", len(clean))
