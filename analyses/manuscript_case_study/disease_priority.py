"""Disease-priority ranking of the Table S4 rows (Methods 5.5; Figure 3).

    python disease_priority.py TABLE_S4 OUTPUT_DIR

TABLE_S4 is the supplementary workbook (sheet Table_S4) or the same rows as a tab-separated file.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUERY_GENE = "PSEN1"


def read_table_s4(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".xlsx":
        return pd.read_excel(path, sheet_name="Table_S4", dtype=str, keep_default_na=False)
    return pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)


def rank_diseases(rows: pd.DataFrame) -> pd.DataFrame:
    rows = rows.copy()
    is_mirna = rows["evidence_entity_type"].str.lower().eq("mirna")
    rows["entity"] = np.where(is_mirna, rows["miRNA_Name"], rows["Gene_Symbol"])
    rows["direct"] = rows["Gene_Symbol"].str.upper().eq(QUERY_GENE) | is_mirna
    rows["score"] = pd.to_numeric(rows["Score"], errors="coerce").fillna(0.0)
    rows["key"] = rows["Disease_ID"].str.strip().where(rows["Disease_ID"].str.strip().ne(""),
                                                       rows["Disease_Name"].str.strip().str.lower())
    groups = []
    for _, g in rows.groupby("key", sort=False):
        groups.append({
            "disease_id": g["Disease_ID"].iloc[0],
            "disease_name": g["Disease_Name"].iloc[0],
            "evidence_rows": len(g),
            "supporting_molecules": g.loc[g["entity"].ne(""), "entity"].nunique(),
            "molecules": ";".join(sorted(set(g["entity"]) - {""})),
            "sources": len(set(g["Source"]) - {"", "N/A"}),
            "publications": len(set(g["Publication_ID"]) - {"", "N/A"}),
            "direct_rows": int(g["direct"].sum()),
            "median_score": float(g["score"].median()),
        })
    out = pd.DataFrame(groups)
    log_norm = lambda s: np.log1p(s) / np.log1p(s.max())
    parts = {
        "evidence_breadth": log_norm(out["evidence_rows"]),
        "support_breadth": log_norm(out["supporting_molecules"]),
        "source_breadth": out["sources"] / out["sources"].max(),
        "publication_breadth": log_norm(out["publications"]),
        "direct_fraction": (out["direct_rows"] / out["evidence_rows"]).round(4),
        "score_signal": out["median_score"].clip(0, 1),
    }
    weights = (0.28, 0.22, 0.14, 0.12, 0.12, 0.12)
    out["priority_score"] = (100 * sum(w * p for w, p in zip(weights, parts.values()))).round(2)
    for name, values in parts.items():
        out[name] = values.round(4)
    out = out.sort_values(["priority_score", "evidence_rows", "median_score"], ascending=False, kind="stable")
    out.insert(0, "rank", range(1, len(out) + 1))
    return out


if __name__ == "__main__":
    table, dest = Path(sys.argv[1]), Path(sys.argv[2])
    ranked = rank_diseases(read_table_s4(table))
    dest.mkdir(parents=True, exist_ok=True)
    ranked.to_csv(dest / "disease_priority_ranking.csv", index=False)
    print(len(ranked), "disease terms")
    print(ranked[["rank", "disease_name", "priority_score", "evidence_rows"]].head(5).to_string(index=False))
