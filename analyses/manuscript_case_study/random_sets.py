"""Annotation burden of the case-study genes against 250 random gene sets (Methods 5.9; Figure S10B-D).

    python random_sets.py DATA_DIR OUTPUT_DIR
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NEURO = "alzheimer|dementia|parkinson|frontotemporal|pick|amyloid|tau|neurodegenerative|cognitive"
SEED, ITERATIONS = 20260502, 250
# Ensembl gene IDs of the case-study genes as recorded in Table S2
CASE_IDS = (
    "ENSG00000080815", "ENSG00000115977", "ENSG00000094916", "ENSG00000105810", "ENSG00000132964",
    "ENSG00000183723", "ENSG00000099942", "ENSG00000169118", "ENSG00000272886", "ENSG00000064393",
    "ENSG00000169047", "ENSG00000117139", "ENSG00000188906", "ENSG00000169967", "ENSG00000102908",
    "ENSG00000074181", "ENSG00000204301", "ENSG00000160991", "ENSG00000130203", "ENSG00000142192",
    "ENSG00000186318", "ENSG00000168036", "ENSG00000186868", "ENSG00000148400", "ENSG00000134250",
    "ENSG00000143801",
)


def run(data: Path):
    case = set(CASE_IDS)
    path = pd.read_parquet(data / "gene_pathways.parquet", columns=["Gene_ID"])
    dis = pd.read_parquet(data / "gene_disease_associations.parquet", columns=["Gene_ID", "Disease_Name"])
    dis["neuro"] = dis.Disease_Name.fillna("").str.contains(NEURO, case=False, regex=True)
    counts = {"pathway_rows": path.Gene_ID.astype(str).value_counts(),
              "disease_rows": dis.Gene_ID.astype(str).value_counts(),
              "neurodegenerative_rows": dis[dis.neuro].Gene_ID.astype(str).value_counts()}
    universe = np.array(sorted((set(counts["pathway_rows"].index) & set(counts["disease_rows"].index)) - case))
    rng = np.random.default_rng(SEED)
    samples = [list(rng.choice(universe, size=len(case), replace=False)) for _ in range(ITERATIONS)]
    null = pd.DataFrame({k: [int(v.reindex(s).fillna(0).sum()) for s in samples] for k, v in counts.items()})
    observed = {k: int(v.reindex(list(case)).fillna(0).sum()) for k, v in counts.items()}
    summary = {k: {"case": observed[k], "random_median": float(null[k].median()), "random_max": int(null[k].max()),
                   "share_of_random_sets_below_case": float((null[k] < observed[k]).mean())} for k in counts}
    return null, summary


if __name__ == "__main__":
    data, dest = Path(sys.argv[1]), Path(sys.argv[2])
    null, summary = run(data)
    dest.mkdir(parents=True, exist_ok=True)
    null.to_csv(dest / "random_sets.csv", index_label="iteration")
    (dest / "random_sets_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary))
