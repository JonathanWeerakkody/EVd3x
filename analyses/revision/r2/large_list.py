"""Table-first workflow on a complete published cargo list (Reviewer 4, minor 5).

Input: every human protein that GO curators annotated to 'extracellular exosome' (GO:0070062) with direct-assay
evidence from Gonzales et al. 2009, urinary exosome proteome (PMID 19056867), downloaded from QuickGO.
The list is submitted as reported (UniProt accessions), resolved against the EVd3x snapshot, and prior EV evidence
is counted with the index publication withheld.
"""
import json, math, subprocess, sys
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parents[1]
data = root / "work" / "data"
out = root / "source_data" / "large_list"
INDEX = "19056867"
ann = pd.read_csv(out / "quickgo_GO0070062_IDA_human.tsv", sep="\t", dtype=str)
lst = ann[ann.REFERENCE == f"PMID:{INDEX}"].drop_duplicates("GENE PRODUCT ID")
pd.DataFrame({"identifier": lst["GENE PRODUCT ID"], "reported_symbol": lst.SYMBOL}).to_csv(out / "input_list.csv", index=False)

# withhold the index publication from the evidence snapshot
ev = pd.read_parquet(data / "ev_evidence_review.parquet")
ev[ev.PubMed_ID.astype(str) != INDEX].to_parquet(out / "_ev_without_index.parquet")
tmp = out / "_snapshot"; tmp.mkdir(exist_ok=True)
for f in ["genes.parquet", "proteins.parquet", "miRNAs.parquet"]:
    (tmp / f).unlink(missing_ok=True); (tmp / f).symlink_to(data / f)
(tmp / "ev_evidence_review.parquet").unlink(missing_ok=True); (tmp / "ev_evidence_review.parquet").symlink_to(out / "_ev_without_index.parquet")
script = Path.home() / "Documents/GitHub/EVd3x/scripts/batch_ev_review.py"
res = subprocess.run([sys.executable, str(script), str(tmp), str(out / "input_list.csv"), str(out / "batch")], capture_output=True, text=True)
print(res.stdout.strip(), res.stderr[-400:])

cov = pd.read_csv(out / "batch" / "resolution_and_coverage.csv", dtype={"identifier": str})
unmatched = cov[cov.matched_accessions == 0].merge(pd.read_csv(out / "input_list.csv"), on="identifier")
resolved = cov[cov.matched_accessions > 0]
with_ev = resolved[resolved.evidence_rows > 0]
summary = {
    "index_pmid": INDEX, "submitted": int(len(cov)), "resolved": int(len(resolved)), "unmatched": int(len(unmatched)),
    "unmatched_identifiers": unmatched.identifier.tolist(),
    "resolved_with_prior_ev_record": int(len(with_ev)),
    "prior_evidence_rows": int(cov.evidence_rows.sum()),
    "median_prior_pmids_per_resolved_input": float(resolved.unique_pubmed_ids.median()),
    "rows_truncated": False,
    "interactive_graph_limit": 25,
    "graph_batches_needed_for_full_list": math.ceil(len(resolved) / 25),
    "evidence_rows_of_index_publication_withheld": int((ev.PubMed_ID.astype(str) == INDEX).sum()),
}
(out / "large_list_summary.json").write_text(json.dumps(summary, indent=1))
for f in ["_ev_without_index.parquet"]: (out / f).unlink()
for f in tmp.iterdir(): f.unlink()
tmp.rmdir()
print(json.dumps({k: v for k, v in summary.items() if k != "unmatched_identifiers"}, indent=1), unmatched[["identifier", "reported_symbol"]].to_string(index=False))
