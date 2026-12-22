"""Figure 4 and Figure S9 from pathway_enrichment_26genes.csv (no screenshots, no stored values)."""
import json
import sys
import textwrap
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
figures = here.parents[1] / "figures"
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "figure-style"))
from kernel import apply_figure_style  # noqa: E402

apply_figure_style()
mpl.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica"], "pdf.fonttype": 42,
                     "font.size": 7})

summary = json.loads((here / "summary.json").read_text())
d = pd.read_csv(here / "pathway_enrichment_26genes.csv")
d["name"] = d.pathway.str.replace(" 39 s ", "'s ", regex=False)
d["name"] = d.name.str[0].str.upper() + d.name.str[1:]
sig = d[d.significant].copy()
COL = {"GO": "#2B6CB0", "KEGG": "#C05621", "Reactome": "#9B2C2C", "WikiPathways": "#2F855A"}
MARK = {"GO": "o", "KEGG": "s", "Reactome": "D", "WikiPathways": "^"}


def letter(fig, x, y, s, title):
    fig.text(x, y, s, fontsize=10, fontweight="bold")
    fig.text(x + .028, y + .001, title, fontsize=8, fontweight="bold")


fig = plt.figure(figsize=(183 / 25.4, 215 / 25.4))
# A: counts and the 20 most significant pathways
letter(fig, .02, .972, "A", "Significant pathways for the 26-gene case-study set")
tested, found = summary["tested_by_source"], summary["significant_by_source"]
fig.text(.048, .953, "   ".join(f"{s}: {found.get(s, 0)} of {tested[s]:,} tested" for s in COL), fontsize=6.5,
         color="#394B5C")
top = sig.nsmallest(20, ["q_value", "p_value"]).iloc[::-1]
ax = fig.add_axes([.335, .545, .20, .385])
for i, r in enumerate(top.itertuples()):
    x = -np.log10(r.q_value)
    ax.plot([0, x], [i, i], color="#D5DDE5", lw=.7, zorder=1)
    ax.scatter(x, i, s=10 + 9 * r.overlap_count, color=COL[r.source], marker=MARK[r.source], zorder=2)
ax.set_yticks(range(len(top)))
ax.set_yticklabels([textwrap.shorten(n, 52, placeholder="…") for n in top.name], fontsize=6)
ax.set_xlim(0, np.ceil(-np.log10(top.q_value.min())) + .5)
ax.set_xlabel("−log10 q", fontsize=6.5)
ax.tick_params(axis="x", labelsize=6)
for s in COL:
    ax.scatter([], [], color=COL[s], marker=MARK[s], s=22, label=s)
ax.legend(loc="upper center", bbox_to_anchor=(-.35, -.085), ncol=4, fontsize=6, handletextpad=.2, columnspacing=.8)
fig.text(.048, .4755, "Marker area increases with the number of overlapping genes.", fontsize=6, color="#394B5C")

# B: the kinase theme
pp = d[(d.pathway == "protein phosphorylation") & (d.source == "GO")].iloc[0]
letter(fig, .585, .905, "B", "Protein phosphorylation (GO)")
fig.text(.613, .88, f"p = {pp.p_value:.2g}   q = {pp.q_value:.2g}   {pp.overlap_count} genes", fontsize=7)
for i, g in enumerate(pp.overlap_genes.split(";")):
    col, row = i % 3, i // 3
    fig.text(.613 + col * .12, .845 - row * .035, g, fontsize=7,
             bbox=dict(boxstyle="round,pad=.35", fc="#E8EEF4", ec="none"))

# C: categories of the significant pathways
cat = {}
for r in sig.itertuples():
    cat.setdefault(r.category, set()).update(r.overlap_genes.split(";"))
cat = pd.Series({k: len(v) for k, v in cat.items()}).sort_values().tail(12)
letter(fig, .585, .742, "C", "Genes per category, significant terms")
ax = fig.add_axes([.78, .545, .185, .182])
ax.barh(range(len(cat)), cat.values, color=["#126A74" if c == "Nervous System" else "#A0C3CE" for c in cat.index])
ax.set_yticks(range(len(cat)))
ax.set_yticklabels([textwrap.shorten(c, 32, placeholder="…") for c in cat.index], fontsize=6)
for i, v in enumerate(cat.values):
    ax.text(v + .3, i, str(v), va="center", fontsize=6)
ax.set_xlim(0, cat.max() * 1.18)
ax.set_xlabel("Unique genes", fontsize=6.5)
ax.tick_params(axis="x", labelsize=6)

# D: nervous-system terms
ns = sig[sig.category == "Nervous System"].nsmallest(12, ["q_value", "p_value"])
total = int((sig.category == "Nervous System").sum())
letter(fig, .02, .462, "D", f"Nervous System category: {len(ns)} of {total} significant pathways")
ax = fig.add_axes([.048, .03, .93, .41])
ax.axis("off")
ax.set(xlim=(0, 1), ylim=(0, len(ns) + 1))
for x, h in [(0, "Pathway"), (.47, "Source"), (.575, "q"), (.665, "Overlapping genes")]:
    ax.text(x, len(ns) + .35, h, fontweight="bold", fontsize=7)
for i, r in enumerate(ns.itertuples()):
    y = len(ns) - 1 - i
    if i % 2 == 0:
        ax.axhspan(y, y + 1, color="#F1F4F6", zorder=0)
    ax.text(.004, y + .5, textwrap.shorten(r.name, 68, placeholder="…"), va="center", fontsize=6.5)
    ax.text(.47, y + .5, r.source, va="center", fontsize=6.5, color=COL[r.source])
    ax.text(.575, y + .5, f"{r.q_value:.1e}", va="center", fontsize=6.5)
    ax.text(.665, y + .5, textwrap.shorten(r.overlap_genes.replace(";", ", "), 52, placeholder="…"), va="center",
            fontsize=6.5)
for ext, dpi in (("pdf", 300), ("png", 1000)):
    fig.savefig(figures / f"Figure_4_recalculated.{ext}", dpi=dpi, facecolor="white")
plt.close(fig)

# Figure S9: cut-off behaviour of the same results
fig, axes = plt.subplots(2, 2, figsize=(183 / 25.4, 130 / 25.4))
fig.subplots_adjust(left=.1, right=.97, top=.94, bottom=.1, hspace=.5, wspace=.4)
a, b, c, e = axes.ravel()
cuts = [.01, .05, .10, .20]
n = [int(((d.p_value <= .05) & (d.q_value <= q)).sum()) for q in cuts]
a.bar(range(4), n, color=["#203245", "#2B6CB0", "#126A74", "#A0C3CE"])
a.set_xticks(range(4), [f"q ≤ {q:g}" for q in cuts])
a.set_ylabel("Significant pathways")
for i, v in enumerate(n):
    a.text(i, v + 3, str(v), ha="center", fontsize=6.5)
src = sig.source.value_counts().reindex(list(COL)).sort_values()
b.barh(src.index, src.values, color=[COL[s] for s in src.index])
b.set_xlabel("Significant pathways at q ≤ 0.10")
best = d.nsmallest(40, "q_value").q_value.to_numpy()
c.plot(range(1, 41), -np.log10(best), marker="o", ms=2.5, lw=.8, color="#203245")
c.axhline(1, ls="--", lw=.7, color="#8A96A3")
c.set_xlabel("Pathway rank")
c.set_ylabel("−log10 q")
sc = e.scatter(sig.pathway_size, sig.overlap_count, c=-np.log10(sig.q_value), s=9, cmap="viridis")
e.set_xscale("log")
e.set_xlabel("Pathway size (genes, log)")
e.set_ylabel("Overlapping genes")
fig.colorbar(sc, ax=e, label="−log10 q")
for ax_, s in zip((a, b, c, e), "ABCD"):
    ax_.text(-.17, 1.05, s, transform=ax_.transAxes, fontsize=10, fontweight="bold")
for ext, dpi in (("pdf", 300), ("png", 600)):
    fig.savefig(figures / f"Figure_S9_recalculated.{ext}", dpi=dpi, facecolor="white")
print("A-top", len(top), "| categories", dict(cat.sort_values(ascending=False)), "| nervous total", total, "| cut-off counts", n)
print(ns[["name", "source", "q_value", "overlap_genes"]].to_string(index=False))
