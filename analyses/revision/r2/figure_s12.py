"""Figure S12: the same disease-first rule applied to ten disease terms, with each set split into
the disease's own genes and the miRNA-target genes added by the rule.
Inputs: source_data/multi_disease/*.csv (written by multi_disease.py)."""
import numpy as np, pandas as pd, matplotlib as mpl, matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.colors import TwoSlopeNorm

exec(open(Path.home() / ".claude/skills/figure-style/kernel.py").read())
apply_figure_style(sizes=(7, 6.5, 6))
mpl.rcParams["font.family"] = "Arial"

R = Path(__file__).resolve().parents[1]
S = R / "source_data/multi_disease"
OUT = R / "source_data/figures"; OUT.mkdir(parents=True, exist_ok=True)

ORDER = ["Alzheimer (curated)", "Alzheimer (rule)", "Alzheimer (broad term)", "Parkinson", "ALS",
         "Colorectal cancer", "Breast cancer", "Lung cancer (NSCLC)", "Type 2 diabetes",
         "Rheumatoid arthritis", "Atherosclerosis"]
LABEL = {"Alzheimer (curated)": "Alzheimer, curated (Table S2)", "Alzheimer (rule)": "Alzheimer, narrow term",
         "Alzheimer (broad term)": "Alzheimer, broad term", "ALS": "ALS", "Lung cancer (NSCLC)": "Lung cancer (NSCLC)"}
DIS, TGT = "#1f5fa8", "#e69f00"          # disease genes / miRNA-target genes (CVD-safe pair)

lay = pd.read_csv(S / "pathway_layers.csv").set_index("set").loc[ORDER]
named = pd.read_csv(S / "named_pathway_rank.csv").set_index("set").loc[ORDER]
area = pd.read_csv(S / "disease_area_log2_vs_background.csv").set_index("set").loc[ORDER]
ev = pd.read_csv(S / "ev_coverage.csv").set_index("set").loc[ORDER]
jac = pd.read_csv(S / "jaccard.csv").set_index("index").loc[ORDER, ORDER]

fig = plt.figure(figsize=(7.0, 5.9))
gs = fig.add_gridspec(2, 3, width_ratios=[0.95, 1.2, 1.0], height_ratios=[1, 1],
                      left=0.20, right=0.93, top=0.905, bottom=0.115, wspace=0.17, hspace=0.42)
y = np.arange(len(ORDER))
ylabels = [LABEL.get(s, s) for s in ORDER]

# A: set composition
ax = fig.add_subplot(gs[0, 0])
ax.barh(y, lay.disease_genes, color=DIS, height=0.7, label="Disease genes")
ax.barh(y, lay.mirna_target_genes, left=lay.disease_genes, color=TGT, height=0.7, label="miRNA-target genes")
ax.set_yticks(y, ylabels); ax.invert_yaxis(); ax.set_xlabel("Genes in set"); ax.set_xlim(0, 52)
fig.legend(loc="upper left", bbox_to_anchor=(0.20, 0.995), ncol=2, handlelength=0.9, columnspacing=1.0,
           frameon=False, fontsize=6.5)
ax.set_title("Same rule, ten disease terms", loc="left", pad=13)
panel_letter(ax, "A", case="upper")

# B: significant pathways per layer, with the rank of the disease-named pathway
ax = fig.add_subplot(gs[0, 1], sharey=fig.axes[0])
f = lambda v: max(v, 0.6)                     # zero drawn at the left edge, marked "0"
for i, s in enumerate(ORDER):
    a, b = lay.loc[s, "disease_significant"], lay.loc[s, "mirna_target_significant"]
    ax.plot([f(a), f(b)], [i, i], color="0.8", lw=1, zorder=1)
    ax.scatter(f(b), i, s=22, color=TGT, zorder=2, edgecolor="white", lw=0.4)
    ax.scatter(f(a), i, s=26, color=DIS, zorder=3, edgecolor="white", lw=0.4)
    r = named.loc[s, "disease_named_rank"]
    ax.text(2400, i, "–" if pd.isna(r) else f"#{int(r)}", va="center", ha="center", fontsize=6,
            color=DIS if not pd.isna(r) and r <= 3 else "0.35", fontweight="bold" if not pd.isna(r) and r <= 3 else None)
ax.set_xscale("log"); ax.set_xlim(0.45, 4200)
ax.set_xticks([0.6, 1, 10, 100, 1000], ["0", "1", "10", "100", "1k"])
ax.set_xlabel("Significant pathways (q ≤ 0.10, p ≤ 0.05)")
ax.text(2400, -0.75, "Rank", ha="center", va="bottom", fontsize=5.5, color="0.25")
ax.axvspan(1300, 4200, color="0.96", zorder=0, lw=0)
ax.tick_params(labelleft=False)
ax.set_title(f"Disease-named pathway: top 3 in {int((named.disease_named_rank <= 3).sum())} of {len(ORDER)}", loc="left", pad=13)
panel_letter(ax, "B", case="upper")

# C: gene-set overlap (Jaccard), lower triangle without the empty first row and last column
ax = fig.add_subplot(gs[0, 2])
short = ["AD cur", "AD nar", "AD brd", "PD", "ALS", "CRC", "BrCa", "NSCLC", "T2D", "RA", "Ath"]
J = jac.values.copy(); J[np.triu_indices_from(J)] = np.nan; J = J[1:, :-1]
im = ax.imshow(J, cmap="Greys", vmin=0, vmax=0.3, aspect="auto")
for i in range(J.shape[0]):
    for j in range(J.shape[1]):
        if J[i, j] >= 0.1:
            ax.text(j, i, f"{J[i, j]:.2f}".lstrip("0"), ha="center", va="center", fontsize=5,
                    color="white" if J[i, j] > 0.17 else "black")
ax.set_xticks(range(J.shape[1]), short[:-1], rotation=90); ax.set_yticks(range(J.shape[0]), short[1:])
ax.yaxis.tick_right()
ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
ax.set_title("Gene overlap between sets (Jaccard)", loc="left", pad=13)
panel_letter(ax, "C", case="upper")

# D: disease-area profile, log2 share of publications vs all gene-disease rows
ax = fig.add_subplot(gs[1, 0:2])
cols = list(area.columns)
A = area.values.clip(-3, 3)
im = ax.imshow(A, cmap="RdBu_r", norm=TwoSlopeNorm(0, -3, 3), aspect="auto")
for i in range(A.shape[0]):
    for j in range(A.shape[1]):
        ax.text(j, i, f"{area.values[i, j]:+.1f}", ha="center", va="center", fontsize=5,
                color="white" if abs(A[i, j]) > 1.8 else "black")
ax.set_yticks(y, ylabels)
ax.set_xticks(range(len(cols)), [c.replace(" Diseases", "").replace(" Disorders", "").replace(" System", "")
                                 .replace("Nutritional and Metabolic", "Nutritional/metabolic") for c in cols],
              rotation=45, ha="right", rotation_mode="anchor")
ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
cb = fig.colorbar(im, ax=ax, fraction=0.022, pad=0.01, ticks=[-3, 0, 3]); cb.set_label("log2 share vs all records", fontsize=6, labelpad=1)
cb.ax.tick_params(labelsize=5.5); cb.outline.set_visible(False)
ax.set_title("Disease areas of each set's association records (MeSH class)", loc="left")
panel_letter(ax, "D", case="upper")

# E: EV evidence coverage by sample category
ax = fig.add_subplot(gs[1, 2])
cats = ["Blood", "Urine", "CSF", "Other biofluids", "Non-cancer cells", "Cancer cells", "Tissue / other"]
E = ev[cats].values * 100
im = ax.imshow(E, cmap="Greens", vmin=0, vmax=100, aspect="auto")
for i in range(E.shape[0]):
    for j in range(E.shape[1]):
        ax.text(j, i, f"{E[i, j]:.0f}", ha="center", va="center", fontsize=5, color="white" if E[i, j] > 60 else "black")
ax.set_yticks(y, [f"{int(a)}/{int(b)}" for a, b in zip(ev.genes_with_ev, ev.genes)])
ax.yaxis.set_label_position("right"); ax.yaxis.tick_right(); ax.set_ylabel("Genes with a human EV record", fontsize=6)
ax.set_xticks(range(len(cats)), ["Blood", "Urine", "CSF", "Other fluids", "Non-cancer cells", "Cancer cells", "Tissue"],
              rotation=45, ha="right", rotation_mode="anchor")
ax.tick_params(length=0); [s.set_visible(False) for s in ax.spines.values()]
ax.set_title("EV evidence for each set (% of genes)", loc="left")
panel_letter(ax, "E", case="upper")

png = OUT / "Figure_S12_multi_disease.png"
fig.savefig(png, dpi=600); fig.savefig(OUT / "Figure_S12_multi_disease.pdf")
r = fig.canvas.get_renderer()
texts = [(t, t.get_window_extent(r)) for t in fig.findobj(mpl.text.Text) if t.get_text().strip() and t.get_visible()]
bad = [(a.get_text()[:25], b.get_text()[:25]) for i, (a, ba) in enumerate(texts) for b, bb in texts[i + 1:]
       if ba.overlaps(bb) and ba.width * bb.width > 0]
out_of_fig = [t.get_text()[:25] for t, bb in texts if bb.x0 < 0 or bb.y0 < 0 or bb.x1 > fig.bbox.x1 or bb.y1 > fig.bbox.y1]
print("overlaps", bad[:20]); print("outside", out_of_fig)
