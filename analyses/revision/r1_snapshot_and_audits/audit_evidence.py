"""Reproduce the revision audits from the archived manuscript and local data snapshot."""
import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("website_checkout", type=Path)
parser.add_argument("submission_tables", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
raw = args.website_checkout / "data_sources"
canonical = args.website_checkout / "sample_databases"
args.output.mkdir(parents=True, exist_ok=True)


def table(name, columns=None):
    return pd.read_parquet(canonical / f"{name}.parquet", columns=columns)


def save(frame, name):
    frame.to_csv(args.output / f"{name}.csv", index=False)


# Check species at experiment level. A single PMID can contain several species.
ves = raw / "05_EV_databases"
exp = pd.read_csv(ves / "vesiclepedia_experiments.txt", sep="\t", dtype=str)
vp = pd.read_csv(ves / "vesiclepedia_proteins_mrnas.txt", sep="\t", dtype=str)
bovine = exp.loc[exp.SAMPLE.eq("Bovine milk"), ["EXPERIMENT ID", "PUBMED ID", "SPECIES", "SAMPLE", "VESICLE TYPE"]]
psen1 = vp.loc[vp["GENE SYMBOL"].eq("PSEN1")].merge(bovine, on="EXPERIMENT ID", suffixes=("_cargo", "_experiment"))
save(psen1, "bovine_psen1_source_records")

ev = table("ev_evidence")
all_contexts = (exp.groupby(["SAMPLE", "SPECIES", "VESICLE TYPE"], dropna=False)
                .size().rename("experiments").reset_index())
save(all_contexts, "vesiclepedia_sample_species_particle_context")
mismatch = all_contexts.loc[~all_contexts["SPECIES"].eq("Homo sapiens")]
print("Vesiclepedia nonhuman experiments with explicit species:", mismatch.dropna(subset=["SPECIES"]).experiments.sum())
print("PSEN1 bovine source records:", len(psen1), "publications:", psen1["PUBMED ID"].nunique())

expression = table("gene_expression", ["Gene_ID", "Localization_System", "Localization_Specific", "Source_Database"])
loc = (expression.loc[expression.Localization_Specific.fillna("").str.contains(r"vesicle|seminal", case=False)]
       .groupby(["Localization_Specific", "Localization_System", "Source_Database"], dropna=False)
       .size().rename("rows").reset_index())
save(loc, "localization_label_audit")
targets = table("miRNA_targets_scored", ["Confidence_Score", "Source_Database"])
print("Target score:", len(targets), targets.Confidence_Score.min(), targets.Confidence_Score.max(), targets.Source_Database.unique())

# Inspect the precise relationships highlighted by reviewers in the submitted export.
lr = table("ligand_receptor_pairs_full")
reviewer_symbols = r"^(?:PSEN1|CTNNB1|CDK\d+|AKT1|GSK3B|ATM|CSNK1\w*|NFAT5|RUNX1)$"
flagged = lr.loc[lr.ligand_gene_symbol.str.match(reviewer_symbols, na=False) |
                 lr.receptor_gene_symbol.str.match(reviewer_symbols, na=False)].copy()
flagged["distinct_cited_pmids"] = flagged.references.fillna("").map(
    lambda value: len(set(re.findall(r"(?<!\d)[1-9]\d{6,7}(?!\d)", value))))
save(flagged, "legacy_relationships_with_reviewed_symbols")

# Retain only simple protein pairs with explicit curated ligand-to-receptor direction
# for this audit. Complexes remain eligible for a separate complex-aware implementation.
cp_dir = raw / "07_cell_communication"
cp = pd.read_csv(cp_dir / "interaction_input.csv", low_memory=False)
prot = pd.read_csv(cp_dir / "protein_input.csv", low_memory=False).set_index("uniprot")
protein_ids = table("proteins", ["Protein_ID", "Corresponding_Gene_Symbol"]).drop_duplicates("Protein_ID")
symbols = protein_ids.set_index("Protein_ID")["Corresponding_Gene_Symbol"]
eligible = cp.loc[cp.directionality.eq("Ligand-Receptor") & cp.is_ppi.eq(True)].copy()
eligible["ligand_gene_symbol"] = eligible.partner_a.map(symbols)
eligible["receptor_gene_symbol"] = eligible.partner_b.map(symbols)
eligible = eligible.dropna(subset=["ligand_gene_symbol", "receptor_gene_symbol"])
eligible = eligible.loc[eligible.partner_b.map(prot.receptor).eq(True) &
                        (eligible.partner_a.map(prot.secreted).eq(True) |
                         eligible.partner_a.map(prot.transmembrane).eq(True))]
eligible = eligible[["ligand_gene_symbol", "receptor_gene_symbol", "id_cp_interaction", "partner_a", "partner_b", "source", "classification"]]
save(eligible, "cellphonedb_directional_protein_pairs")
pairs = eligible[["ligand_gene_symbol", "receptor_gene_symbol"]].drop_duplicates()
roles = lr.merge(pairs, how="left", indicator=True)
print("Legacy pairs:", len(lr), "with strict CPDB corroboration:", roles._merge.eq("both").sum())
assert not ((eligible.ligand_gene_symbol == "PSEN1") & eligible.receptor_gene_symbol.isin(["CTNNB1", "NOTCH1", "NOTCH2"])).any()

# Re-query two independent published input panels after removing their PMIDs from the
# reference lookup. This evaluates retrieval, provenance coverage, and rank sensitivity.
# It does not estimate diagnostic accuracy, unreported negatives, or EV localization.
case_rows = [
    ("Sharma plasma EV fraction", "39141927", "RAP1B FLOT1 FLOT2 SLC2A1 SLC7A5 PSMD1 CKAP4 LEF1 PAX5 TCL1A"),
    ("CRC plasma EV marker panel", "39940785", "HSPA8 CD9 CD63"),
]
gene = table("genes", ["Gene_ID", "Gene_Symbol"])
assert ev["PubMed_ID"].notna().any()
ev = ev.loc[~ev.PubMed_ID.astype(str).isin([case[1] for case in case_rows])].copy()
ev["PMID"] = ev.PubMed_ID.astype(str).where(ev.PubMed_ID.astype(str).str.fullmatch(r"[1-9]\d{6,7}"))
pubs = table("publication_details", ["PubMed_ID", "EV_Track_ID"])
reported_track = set(pubs.loc[pubs.EV_Track_ID.astype(str).str.fullmatch(r"EV\d+"), "PubMed_ID"].astype(str))
out = []
providers = []
for label, study_id, panel in case_rows:
    for symbol in panel.split():
        gene_ids = gene.loc[gene.Gene_Symbol.eq(symbol), "Gene_ID"]
        protein_accessions = protein_ids.loc[protein_ids.Corresponding_Gene_Symbol.eq(symbol), "Protein_ID"]
        hits = ev.loc[ev.Molecule_Standard_ID.isin(protein_accessions) & ev.Molecule_Type.eq("Protein")]
        plasma = hits.loc[hits.Sample_Type.fillna("").str.fullmatch(r"(?:human |blood )?plasma", case=False)]
        for provider in ("EVd3x combined", "Vesiclepedia", "ExoCarta", "SVAtlas"):
            subset = hits if provider == "EVd3x combined" else hits.loc[
                hits.Source_Database.fillna("").str.split(",").map(
                    lambda labels: provider in {label.strip() for label in labels})]
            sample = subset.Sample_Type.fillna("").str.fullmatch(r"(?:human |blood )?plasma", case=False)
            providers.append({"panel": label, "symbol": symbol, "provider": provider,
                              "any_sample_pmids": subset.PMID.nunique(),
                              "plasma_pmids": subset.loc[sample, "PMID"].nunique()})
        n_sources = len({s.strip() for cell in hits.Source_Database.dropna()
                         for s in cell.split(",") if s.strip()})
        n_pmids = hits.PMID.nunique()
        current = np.log1p(len(hits)) * (1 + 0.25 * np.log1p(n_sources)) * (1 + 0.10 * np.log1p(n_pmids))
        out.append({
            "panel": label, "panel_pmid_held_out": study_id, "symbol": symbol,
            "mapped_human_gene": bool(len(gene_ids)), "mapped_human_protein": bool(len(protein_accessions)),
            "historical_rows_all_sample_labels": len(hits), "unique_pubmed_ids": n_pmids,
            "distinct_catalog_labels": n_sources, "strict_plasma_label_pmids": plasma.PMID.nunique(),
            "ev_track_linked_pmids": hits.PMID[hits.PMID.isin(reported_track)].nunique(),
            "rows_with_isolation_method": int((~hits.Isolation_Method.fillna("").str.strip().str.lower().isin({"", "na", "n/a", "-"})).sum()),
            "review_priority_formula": current,
            "pubmed_examples": ";".join(sorted(plasma.PMID.dropna().unique())[:3]),
        })
baseline = pd.DataFrame(providers)
save(baseline, "provider_retrieval_by_input")
baseline_summary = (baseline.assign(any_covered=baseline.any_sample_pmids.gt(0),
                                    plasma_covered=baseline.plasma_pmids.gt(0))
                    .groupby(["panel","provider"],sort=False)
                    .agg(inputs=("symbol","size"), any_covered=("any_covered","sum"),
                         plasma_covered=("plasma_covered","sum")).reset_index())
save(baseline_summary, "provider_retrieval_summary")
panels = pd.DataFrame(out)
grouped = panels.groupby("panel", sort=False)
panels["rank_composite"] = grouped["review_priority_formula"].rank(method="min", ascending=False).astype(int)
panels["rank_unique_pmid"] = grouped["unique_pubmed_ids"].rank(method="min", ascending=False).astype(int)
panels["rank_matched_sample_pmid"] = grouped["strict_plasma_label_pmids"].rank(method="min", ascending=False).astype(int)
save(panels, "external_input_panel_retrieval")
for name, part in panels.groupby("panel", sort=False):
    print(name, "n =", len(part), "reported =", int(part.unique_pubmed_ids.gt(0).sum()),
          "plasma label =", int(part.strict_plasma_label_pmids.gt(0).sum()),
          "rho composite/PMIDs =", round(spearmanr(part.rank_composite, part.rank_unique_pmid).statistic, 3))

# Compute distinct-study and molecular support from canonical disease rows.
# Table S4 has unquoted commas in its free-text CSV fields; use Parquet here.
disease = table("gene_disease_associations", ["Gene_Symbol", "Disease_ID", "Disease_Name",
                                              "Score", "Source", "Publication_ID"])
disease["pmid"] = disease.Publication_ID.astype(str).str.replace(r"\.0$", "", regex=True)
disease["pmid"] = disease.pmid.where(disease.pmid.str.fullmatch(r"[1-9]\d{6,7}"))
disease["label"] = disease.Disease_Name.fillna("")
fixed = "PSEN1 APP BACE1 MAPT APOE PSEN2 NOTCH1 NOTCH2 NOTCH3 NOTCH4 CTNNB1 LRRK2 IRS1 HIPK2 KDM5B DCP1A CBX5 CDK6 CDK8 CRKL CSNK1G1 MAP3K2 AAK1 NFAT5 ORAI2 CMTM4"
contexts = [("PSEN1 fixed gene set", fixed)] + [(label, panel) for label, _, panel in case_rows]
sensitivity = []
for label, panel in contexts:
    hits = disease.loc[disease.Gene_Symbol.isin(panel.split()) & disease.Disease_ID.notna()].copy()
    groups = (hits.groupby("Disease_ID")
              .agg(disease=("label", "first"), rows=("label", "size"),
                   unique_pmids=("pmid", "nunique"), genes=("Gene_Symbol", "nunique"),
                   sources=("Source", "nunique"), median_source_score=("Score", "median"))
              .reset_index())
    groups["panel"] = label
    groups["rank_rows"] = groups.rows.rank(method="min", ascending=False).astype(int)
    groups["rank_unique_pmids"] = groups.unique_pmids.rank(method="min", ascending=False).astype(int)
    groups["rank_distinct_genes"] = groups.genes.rank(method="min", ascending=False).astype(int)
    groups["top10_row_rank"] = groups.rank_rows.le(10)
    groups["top10_unique_pmid_rank"] = groups.rank_unique_pmids.le(10)
    print(label, "disease groups", len(groups), "top-10-cutoff overlap",
          (groups.top10_row_rank & groups.top10_unique_pmid_rank).sum(),
          "top-10 sizes", groups.top10_row_rank.sum(), groups.top10_unique_pmid_rank.sum())
    sensitivity.append(groups)
save(pd.concat(sensitivity, ignore_index=True), "disease_publication_sensitivity")
