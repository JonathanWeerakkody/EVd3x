"""Figures 1, 3 and 5 drawn from computed values (figures_1_3_values.json, figure_5_cell_context.json, Table S4).

Panels that were verified (1A, 1B, 1G) are cropped from the submitted art
in source_data/recalculation/original_art. Every number drawn here is read from the saved results.
"""
import collections
import json
import re
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.patches import FancyBboxPatch
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
here = Path(__file__).resolve().parents[3] / "revision_2026-11" / "source_data" / "recalculation"  # R1 inputs
figures = Path(__file__).resolve().parents[2] / "source_data" / "figures"  # R2 outputs
figures.mkdir(parents=True, exist_ok=True)
art = here / "original_art"
sys.path.insert(0, str(Path.home() / ".claude" / "skills" / "figure-style"))
from kernel import apply_figure_style  # noqa: E402

apply_figure_style()
mpl.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica"], "pdf.fonttype": 42,
                     "font.size": 7})
INK, GREY, TEAL, BLUE, RED, GOLD = "#14212E", "#6B7280", "#12807A", "#2B6CB0", "#C53030", "#E39A12"

values = json.loads((here / "figures_1_3_values.json").read_text())
cells = json.loads((here / "figure_5_cell_context.json").read_text())
comm = json.loads((here / "figure_5_cell_pairs.json").read_text())
s4 = pd.read_csv(here.parent / "supplementary_table_sources" / "Table_S4_disease_association_export.tsv",
                 sep="\t", dtype=str)
PATHWAYS_SIGNIFICANT = int(pd.read_csv(here / "pathway_enrichment_26genes.csv").significant.sum())


def letter(fig, x, y, s, title=""):
    fig.text(x, y, s, fontsize=10.5, fontweight="bold", color="black")
    if title:
        fig.text(x + .03, y + .0005, title, fontsize=8, fontweight="bold", color=INK)


def blank(fig, rect):
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    return ax


def crop(fig, rect, name, box):
    ax = fig.add_axes(rect)
    ax.imshow(np.asarray(Image.open(art / name).convert("RGB").crop(box)), interpolation="lanczos")
    ax.set_anchor("NW")
    ax.axis("off")


def card(ax, x, y, w, h, color="#F3F6F9"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.02", fc=color, ec="#D5DDE6",
                                lw=.6))


def save(fig, stem, width_px):
    dpi = width_px / fig.get_figwidth()
    for ext in ("png", "pdf"):
        fig.savefig(figures / f"{stem}.{ext}", dpi=dpi, facecolor="white")
    plt.close(fig)
    print("wrote", stem)


# ---------------------------------------------------------------- Figure 1
def network_state():
    nodes, edges = collections.OrderedDict(), []
    for element in values["network"]["elements"]:
        data = element["data"]
        if "source" in data:
            edges.append(data)
        elif data["id"] not in nodes or data.get("is_seed"):
            nodes[data["id"]] = data
    return nodes, edges


def layout(ids, edges, seed=7, steps=900):
    """Fruchterman-Reingold with weak gravity (numpy only)."""
    rng = np.random.default_rng(seed)
    index = {n: i for i, n in enumerate(ids)}
    pairs = np.array([(index[e["source"]], index[e["target"]]) for e in edges])
    pos = rng.uniform(-1, 1, (len(ids), 2))
    k = 1.9 / np.sqrt(len(ids))
    for step in range(steps):
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.sqrt((delta ** 2).sum(-1)) + 1e-3
        np.fill_diagonal(dist, np.inf)
        force = (delta * (k * k / dist ** 2)[..., None]).sum(1)
        d = pos[pairs[:, 0]] - pos[pairs[:, 1]]
        pull = d * (np.linalg.norm(d, axis=1) / k)[:, None] * .55
        np.add.at(force, pairs[:, 0], -pull)
        np.add.at(force, pairs[:, 1], pull)
        force -= pos * .22
        length = np.linalg.norm(force, axis=1) + 1e-9
        temp = .09 * (1 - step / steps) + .002
        pos += force / length[:, None] * np.minimum(length, temp)[:, None]
    # push overlapping markers apart
    for _ in range(200):
        delta = pos[:, None, :] - pos[None, :, :]
        dist = np.sqrt((delta ** 2).sum(-1)) + 1e-9
        np.fill_diagonal(dist, np.inf)
        push = np.clip(.11 - dist, 0, None)
        pos += (delta / dist[..., None] * push[..., None]).sum(1) * .25
    pos -= (pos.max(0) + pos.min(0)) / 2
    pos /= np.abs(pos).max(0)
    return {n: pos[i] for n, i in index.items()}


def figure1():
    nodes, edges = network_state()
    types = collections.Counter(n["type"] for n in nodes.values())
    seeds = sum(bool(n.get("is_seed")) for n in nodes.values())
    ev = sum(bool(n.get("is_ev")) for n in nodes.values())
    stats = values["network"]["stats"]

    fig = plt.figure(figsize=(7.2, 7.2 * 4884 / 3716))
    crop(fig, [0, .712, 1, .288], "Figure_1_label_fixed.png", (0, 0, 3716, 1395))
    crop(fig, [0, .560, .31, .146], "Figure_1.png", (0, 1405, 1140, 2190))

    letter(fig, .335, .690, "C", "Current system")
    ax = blank(fig, [.335, .560, .31, .122])
    for i, (v, name) in enumerate([(seeds, "SEEDS"), (len(nodes) - seeds, "INFERRED"), (len(nodes), "NODES"),
                                   (len(edges), "EDGES")]):
        card(ax, i * .25 + .005, .48, .23, .50)
        ax.text(i * .25 + .12, .80, f"{v:,}", ha="center", va="center", fontsize=9, fontweight="bold", color=INK)
        ax.text(i * .25 + .12, .60, name, ha="center", va="center", fontsize=5.5, color=GREY)
    ax.text(.0, .28, f"Upstream miRNA cap {stats['inferred_cap']} | downstream target cap "
            f"{stats['inferred_downstream_cap']}", fontsize=6, color=GREY)
    ax.text(.0, .10, "Expansion: shared targets, then top-scored", fontsize=6, color=GREY)

    letter(fig, .675, .690, "D", "System snapshot")
    ax = blank(fig, [.675, .535, .31, .147])
    rows = [("EV-supported nodes", ev), ("Significant pathways (26 genes)", PATHWAYS_SIGNIFICANT),
            ("Disease-association rows (Table S4)", len(s4)), ("mRNAs", types["Gene"]),
            ("Proteins", types["Protein"]), ("miRNAs", types["miRNA"])]
    for i, (name, v) in enumerate(rows):
        y = .90 - i * .165
        ax.text(0, y, name, fontsize=6.5, color=INK, va="center")
        ax.text(1, y, f"{v:,}", fontsize=6.5, fontweight="bold", color=INK, va="center", ha="right")

    letter(fig, .012, .525, "E", "Evidence graph")
    ax = fig.add_axes([.005, .012, .60, .488])
    ax.axis("off")
    ids = list(nodes)
    pos = layout(ids, edges)
    ax.add_collection(LineCollection([[pos[e["source"]], pos[e["target"]]] for e in edges if e["source_db"] != "Coding"],
                                     colors="#9AA5B1", linewidths=.35, zorder=1))
    ax.add_collection(LineCollection([[pos[e["source"]], pos[e["target"]]] for e in edges if e["source_db"] == "Coding"],
                                     colors="#48A868", linewidths=.5, linestyles="dashed", zorder=1))
    style = {"miRNA": ("D", "#2C9AB7", 26), "Gene": ("s", "#6C8EE3", 34), "Protein": ("o", "#E05A5A", 34)}
    for kind, (marker, color, size) in style.items():
        group = [n for n in ids if nodes[n]["type"] == kind]
        xy = np.array([pos[n] for n in group])
        ax.scatter(xy[:, 0], xy[:, 1], marker=marker, s=[size * (2 if nodes[n].get("is_seed") else 1) for n in group],
                   c=color, edgecolors=[INK if nodes[n].get("is_seed") else GOLD if nodes[n].get("is_ev") else "white"
                                        for n in group],
                   linewidths=[1.4 if nodes[n].get("is_seed") else .8 for n in group], zorder=2)
    protein_names = {nodes[m]["label"].replace(" protein", "").replace("hsa-", "") for m in ids if nodes[m]["type"] == "Protein"}
    for n in ids:
        x, y = pos[n]
        kind = nodes[n]["type"]
        name = nodes[n]["label"].replace(" protein", "").replace("hsa-", "")
        if kind == "miRNA" and not nodes[n].get("is_seed"):
            continue                       # 40+ non-seed miRNAs: listed in Table S2, not labelled
        if nodes[n].get("is_seed") and kind == "miRNA":
            continue
        # each gene is labelled once, at its protein node (outer ring) when one is drawn
        if kind == "Gene" and not nodes[n].get("is_seed") and name in protein_names:
            continue
        ax.text(x, y - .03, name, fontsize=5 if not nodes[n].get("is_seed") else 6.5,
                ha="center", va="top", color=INK, fontweight="bold" if nodes[n].get("is_seed") else "normal", zorder=3)
    mirna_seeds = sorted((n for n in ids if nodes[n].get("is_seed") and nodes[n]["type"] == "miRNA"),
                         key=lambda n: -pos[n][1])
    anchor = np.mean([pos[n] for n in mirna_seeds], axis=0)
    for i, n in enumerate(mirna_seeds):
        ax.annotate(nodes[n]["label"].replace("hsa-", ""), xy=pos[n], xytext=(anchor[0] - .62, anchor[1] + .20 - i * .085),
                    fontsize=6.5, fontweight="bold", color=INK, va="center", zorder=4,
                    arrowprops=dict(arrowstyle="-", color=INK, lw=.5, shrinkA=1, shrinkB=3))
    ax.set_xlim(-1.07, 1.07)
    ax.set_ylim(-1.09, 1.05)

    ax = blank(fig, [.615, .335, .13, .165])
    items = [("D", "#2C9AB7", "miRNA"), ("s", "#6C8EE3", "mRNA"), ("o", "#E05A5A", "Protein")]
    ax.text(0, .97, "Graph legend", fontsize=6.5, fontweight="bold", color=INK)
    for i, (marker, color, name) in enumerate(items):
        ax.plot(.06, .86 - i * .11, marker, color=color, ms=4)
        ax.text(.18, .86 - i * .11, name, fontsize=6, va="center")
    for i, (edge, name) in enumerate([(INK, "Query seed"), (GOLD, "EV-supported")]):
        ax.plot(.06, .52 - i * .11, "o", mfc="white", mec=edge, mew=1.2, ms=4.5)
        ax.text(.18, .52 - i * .11, name, fontsize=6, va="center")
    for i, (color, ls, name) in enumerate([("#9AA5B1", "-", "miRNA to mRNA"), ("#48A868", "--", "mRNA to protein")]):
        ax.plot([0, .13], [.29 - i * .11] * 2, ls=ls, color=color, lw=1)
        ax.text(.18, .29 - i * .11, name, fontsize=6, va="center")

    letter(fig, .755, .505, "F", "Collective expression")
    ax = blank(fig, [.755, .262, .235, .237])
    for i, row in enumerate(values["collective"]["summary"][:6]):
        y = .95 - i * .17
        gene, mirna = 100 * row["Gene_Score"], 100 * row["miRNA_Score"]
        ax.text(0, y, row["Localization_System"].replace("Immune & Hematopoietic", "Immune & Hematopoietic"),
                fontsize=6.2, color=INK, fontweight="bold")
        parts = ([f"mRNA/protein {gene:.0f}%"] if gene else []) + [f"miRNA {mirna:.0f}%"]
        ax.text(0, y - .07, " · ".join(parts), fontsize=6, color=GREY)

    crop(fig, [.615, .008, .38, .232], "Figure_1.png", (2288, 3715, 3716, 4884))
    save(fig, "Figure_1_R2", 3716)
    return {"nodes": len(nodes), "edges": len(edges), "seeds": seeds, "ev": ev, "types": dict(types)}


# ---------------------------------------------------------------- Figure 3
def categories(groups):
    out = collections.defaultdict(list)
    for g in groups:
        found = {re.sub(r"\s*\([A-Z]\d+\)\s*$", "", part.strip()) for mesh in g["mesh"] for part in mesh.split(";")
                 if part.strip() and part.strip().lower() not in ("none", "nan")} or {"Uncategorized"}
        for name in found:
            out[name].append(g)
    return out


def short(name, n=44):
    return name if len(name) <= n else name[: n - 1].rstrip() + "…"


def figure3():
    groups = values["disease"]["groups"]
    cats = categories(groups)
    ordered = sorted(cats.items(), key=lambda kv: -len(kv[1]))[:12]
    fig = plt.figure(figsize=(7.2, 7.2 * 6767 / 7004))

    letter(fig, .012, .972, "A", "Disease categories")
    names = [short(k.replace("Congenital, Hereditary, and Neonatal Diseases and Abnormalities",
                             "Congenital, Hereditary and Neonatal"), 36) for k, _ in ordered]
    counts = [len(v) for _, v in ordered]
    pubs = [sum(g["publication_count"] for g in v) for _, v in ordered]
    colors = [TEAL if k == "Nervous System Diseases" else "#B7C4D1" for k, _ in ordered]
    for left, data, title in ((.255, counts, "Disease terms"), (.468, pubs, "Linked publications*")):
        ax = fig.add_axes([left, .600, .15, .345])
        ax.barh(range(len(data)), data, color=colors)
        ax.set_ylim(len(data) - .4, -.6)
        ax.set_yticks(range(len(data)))
        ax.set_yticklabels(names if left < .3 else [], fontsize=6)
        for i, v in enumerate(data):
            ax.text(v + max(data) * .02, i, f"{v:,}", va="center", fontsize=5.8)
        ax.set_title(title, fontsize=6.8, loc="left")
        ax.set_xticks([])
        ax.spines[["bottom", "right", "top"]].set_visible(False)
        ax.set_xlim(0, max(data) * 1.22)
    fig.text(.255, .587, "*Summed over disease terms; a publication can count in more than one term.", fontsize=5.5,
             color=GREY)

    letter(fig, .655, .972, "B", "Nervous System Diseases")
    nervous = cats["Nervous System Diseases"]
    top = sorted(nervous, key=lambda g: -g["priority_score"])[:5]
    ax = blank(fig, [.655, .590, .335, .370])
    ax.text(0, .965, f"{len(nervous)} disease terms · mean priority "
            f"{np.mean([g['priority_score'] for g in nervous]):.1f}", fontsize=6.3, color=GREY)
    for i, g in enumerate(top):
        y = .78 - i * .17
        card(ax, 0, y, 1, .145)
        ax.text(.03, y + .072, short(g["display_name"], 40), fontsize=6.6, va="center", color=INK, fontweight="bold")
        ax.text(.97, y + .072, f"{g['priority_score']:.1f}", fontsize=7, va="center", ha="right", color=BLUE,
                fontweight="bold")

    letter(fig, .012, .555, "C", "Highest-priority disease terms")
    best = sorted(groups, key=lambda g: -g["priority_score"])[:15]
    ax = fig.add_axes([.255, .115, .31, .415])
    cmap = mpl.colors.LinearSegmentedColormap.from_list("direct", ["#C9CFD8", TEAL])
    for i, g in enumerate(best):
        frac = g["direct_evidence_count"] / g["counts"]["evidence_rows"]
        ax.plot([0, g["priority_score"]], [i, i], color="#D5DDE6", lw=1, zorder=1)
        ax.scatter(g["priority_score"], i, s=34, color=cmap(frac), edgecolor=INK, linewidth=.4, zorder=2)
    ax.set_ylim(len(best) - .4, -.6)
    ax.set_yticks(range(len(best)))
    ax.set_yticklabels([short(g["display_name"], 40) for g in best], fontsize=6)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Review-priority score (0–100)", fontsize=6.5)
    ax.spines[["right", "top"]].set_visible(False)
    bar = fig.add_axes([.255, .022, .20, .010])
    mpl.colorbar.ColorbarBase(bar, cmap=cmap, orientation="horizontal", ticks=[0, .5, 1])
    bar.tick_params(labelsize=5.5, length=2, pad=1)
    fig.text(.465, .022, "Fraction of rows from\nthe query gene (PSEN1)", fontsize=5.8, va="bottom")

    letter(fig, .60, .555, "D", "Selected record")
    g = best[0]
    rows = s4[s4.Disease_ID == g["Disease_ID"]]
    by_gene = rows.Gene_Symbol.value_counts()
    ax = blank(fig, [.60, .02, .392, .525])
    card(ax, 0, .905, 1, .08, "#E3EEFB")
    ax.text(.02, .945, g["display_name"], fontsize=6.8, fontweight="bold", va="center")
    ax.text(.98, .945, f"{g['priority_score']:.1f}", fontsize=7.5, fontweight="bold", color=BLUE, va="center", ha="right")
    facts = [f"{len(rows)} association rows · {g['publication_count']} publications · {g['source_count']} sources",
             "Rows by gene: " + ", ".join(f"{k} {v}" for k, v in by_gene.items()),
             "Rows by source: " + ", ".join(f"{k} {v}" for k, v in list(g["source_breakdown"].items())[:3]) + ",",
             "   " + ", ".join(f"{k} {v}" for k, v in list(g["source_breakdown"].items())[3:])]
    for i, text in enumerate(facts):
        ax.text(0, .865 - i * .042, text, fontsize=6, color=INK)
    columns, xs = ["Gene", "Score", "Association", "Source", "PubMed"], [0, .12, .24, .62, .82]
    for x, name in zip(xs, columns):
        ax.text(x, .675, name, fontsize=6.2, fontweight="bold")
    linked = rows.assign(pmid=rows.Publication_ID.str.extract(r"(\d{6,9})", expand=False)).dropna(subset=["pmid"])
    sample = pd.concat([linked[linked.Gene_Symbol == "PSEN1"].head(10), linked[linked.Gene_Symbol != "PSEN1"].head(2)])
    for i, (_, r) in enumerate(sample.iterrows()):
        y = .625 - i * .05
        if i % 2 == 0:
            ax.axhspan(y - .014, y + .031, color="#F3F6F9", zorder=0)
        assoc = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", str(r.Association_Type))
        for x, value in zip(xs, [r.Gene_Symbol, f"{float(r.Score):.2f}", short(assoc, 24), r.Source, r.pmid]):
            ax.text(x, y, value, fontsize=5.8)
    ax.text(0, .01, f"{len(sample)} of {len(rows)} rows shown; all rows are in Table S4.", fontsize=5.8, color=GREY)
    save(fig, "Figure_3_recalculated", 4320)
    return {"terms": len(groups), "top": [(x["display_name"], x["priority_score"]) for x in best[:6]],
            "nervous": [len(nervous), round(float(np.mean([x["priority_score"] for x in nervous])), 1),
                        sum(x["publication_count"] for x in nervous)],
            "neoplasms": len(cats["Neoplasms"])}


# ---------------------------------------------------------------- Figure 5
SYSTEM_COLORS = {"Nervous System": TEAL, "Immune System": "#8B5CF6", "Digestive System": "#C05621"}


def pairs_panel(fig):
    """C: curated ligand-receptor candidates from oligodendrocytes (the top nervous-system context)."""
    interactions = comm["response"]["interactions"]
    table = {(x["receptor"], x["target_cell"]): x for x in interactions}
    receptors = sorted({x["receptor"] for x in interactions})
    nervous = ["Astrocytes", "Excitatory Neurons", "Inhibitory Neurons", "Microglial Cells", "Oligodendrocytes",
               "Oligodendrocyte Precursor Cells", "Schwann Cells", "Muller Glia Cells", "Bipolar Cells",
               "Horizontal Cells"]
    immune = ["Monocytes", "Dendritic Cells"]
    targets = nervous + immune
    labels = {"Oligodendrocyte Precursor Cells": "OPCs", "Muller Glia Cells": "M\u00fcller glia",
              "Excitatory Neurons": "Excitatory neurons", "Inhibitory Neurons": "Inhibitory neurons",
              "Microglial Cells": "Microglia", "Schwann Cells": "Schwann cells", "Bipolar Cells": "Bipolar cells",
              "Horizontal Cells": "Horizontal cells", "Dendritic Cells": "Dendritic cells"}
    letter(fig, .012, .525, "C", "APP from oligodendrocytes: receiving cells that express a curated receptor")
    x_of = {t: i + (.6 if t in immune else 0) for i, t in enumerate(targets)}
    values_ = [table[(r, t)]["score"] for r in receptors for t in targets
               if (r, t) in table and table[(r, t)]["receptor_expr"] > 0]
    norm = mpl.colors.Normalize(min(values_), max(values_))
    cmap = mpl.colors.LinearSegmentedColormap.from_list("pair", ["#DCEBEA", "#12807A", "#0B3D3A"])
    ax = fig.add_axes([.135, .332, .74, .130])
    for j, receptor in enumerate(receptors):
        for target in targets:
            row = table.get((receptor, target))
            x = x_of[target]
            if not row or row["receptor_expr"] <= 0:
                ax.text(x, j, "\u2013", ha="center", va="center", fontsize=6.5, color="#A0A9B5")
                continue
            color = cmap(norm(row["score"]))
            ax.add_patch(mpl.patches.Rectangle((x - .46, j - .44), .92, .88, color=color))
            ax.text(x, j, f"{row['score']:.1f}", ha="center", va="center", fontsize=6,
                    color="white" if norm(row["score"]) > .42 else INK)
    ax.set_xlim(-.6, x_of[targets[-1]] + .6)
    ax.set_ylim(len(receptors) - .5, -.5)
    ax.set_yticks(range(len(receptors)))
    ax.set_yticklabels([f"APP \u2192 {r}" for r in receptors], fontsize=6.3)
    ax.set_xticks([x_of[t] for t in targets])
    ax.set_xticklabels([labels.get(t, t) for t in targets], fontsize=5.8, rotation=32, ha="left", rotation_mode="anchor")
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    bar = fig.add_axes([.895, .337, .012, .115])
    mpl.colorbar.ColorbarBase(bar, cmap=cmap, norm=norm)
    bar.tick_params(labelsize=5.5, length=2, pad=1)
    bar.set_title("Pair\nscore", fontsize=5.8, pad=3)
    fig.text(.135, .317, "Nervous-system receivers, then two immune receivers.  \u2013 : no receptor expression recorded.  "
             "Candidates only; no transfer or signaling is shown.", fontsize=5.8, color=GREY)


def roles_panel(fig):
    """D: why the imported PSEN1 pairs fail the role test, against the APP pairs that pass it."""
    letter(fig, .012, .285, "D", "Role review: appearing in many databases does not make a signaling pair")
    pairs = comm["pairs"]
    labels_n = {k: len(v["imported_sources"]) for k, v in pairs.items()}
    rows = []
    for key, meaning, partner_ok in [
            ("PSEN1-NOTCH1", "\u03b3-secretase cleaves\nNotch1", pairs["PSEN1-NOTCH1"]["partner_is_curated_receptor"]),
            ("PSEN1-NOTCH2", "\u03b3-secretase cleaves\nNotch2", pairs["PSEN1-NOTCH2"]["partner_is_curated_receptor"]),
            ("PSEN1-CTNNB1", "Intracellular protein\nassociation", pairs["PSEN1-CTNNB1"]["partner_is_curated_receptor"])]:
        v = pairs[key]
        rows.append((key.replace("-", " \u2192 "), str(labels_n[key]), v["curated_rows"] > 0, v["ligand_is_curated_ligand"],
                     partner_ok, meaning, "Excluded:\nmolecular context"))
    receptors = sorted({x["receptor"] for x in comm["response"]["interactions"]})
    low, high = comm["app_labels"]["min"], comm["app_labels"]["max"]
    rows.append((f"APP \u2192 {len(receptors)} receptors", f"{low}\u2013{high}", True, True, True,
                 "Curated ligand-to-\nreceptor records", "Retained:\ncandidate to test"))
    ax = blank(fig, [.012, .028, .976, .243])
    xs = [.005, .185, .295, .405, .515, .625, .83]
    heads = ["Imported pair", "Source\nlabels", "Curated\npair", "Curated\nligand", "Curated\nreceptor",
             "What the records support", "Decision"]
    for k_, (x, head) in enumerate(zip(xs, heads)):
        ax.text(x + (.03 if 0 < k_ < 5 else 0), .915, head, fontsize=6.4, fontweight="bold", va="center",
                ha="center" if 0 < k_ < 5 else "left")
    ax.plot([0, 1], [.83, .83], color=INK, lw=.8)
    for i, row in enumerate(rows):
        y = .715 - i * .205
        keep = row[6].startswith("Retained")
        ax.add_patch(mpl.patches.Rectangle((0, y - .095), 1, .19, color="#E4F2F0" if keep else "#F4F6F8", zorder=0))
        ax.text(xs[0], y, row[0], fontsize=6.6, fontweight="bold", va="center")
        ax.text(xs[1] + .03, y, row[1], fontsize=6.6, va="center", ha="center")
        for x, ok in zip(xs[2:5], row[2:5]):
            ax.text(x + .03, y, "Yes" if ok else "No", fontsize=6.6, va="center", ha="center",
                    color=TEAL if ok else RED, fontweight="bold")
        ax.text(xs[5], y, row[5], fontsize=6.2, va="center")
        ax.text(xs[6], y, row[6], fontsize=6.2, va="center", color=TEAL if keep else INK,
                fontweight="bold" if keep else "normal")
    fig.text(.012, .008, "Source labels are the database tags in the imported catalogue; several tags derive from "
             "the same primary resource.", fontsize=5.8, color=GREY)


def figure5():
    rank = cells["cell_ranking"]
    top = rank[:15]
    fig = plt.figure(figsize=(7.2, 7.2 * 7687 / 6881))

    letter(fig, .012, .972, "A", "Cell-context ranking")
    ax = fig.add_axes([.225, .590, .25, .360])
    for i, r in enumerate(top):
        color = SYSTEM_COLORS.get(r["System"], "#8A94A3")
        ax.plot([0, r["composite_context_score"]], [i, i], color=color, lw=.9, alpha=.55)
        ax.scatter(r["composite_context_score"], i, s=26, color=color, zorder=3)
        if r["carryover_flagged"]:
            ax.scatter(r["composite_context_score"], i, s=80, facecolor="none", edgecolor=GOLD, linewidth=.9,
                       linestyle="--", zorder=2)
    ax.set_ylim(len(top) - .4, -.6)
    ax.set_yticks(range(len(top)))
    ax.set_yticklabels([short(r["Cell_Type"], 32) for r in top], fontsize=6)
    ax.set_xlim(0, 95)
    ax.set_xlabel("Composite context score", fontsize=6.5)
    ax.spines[["right", "top"]].set_visible(False)
    handles = [mpl.lines.Line2D([], [], marker="o", ls="", color=c, ms=4, label=n.replace(" System", ""))
               for n, c in SYSTEM_COLORS.items()]
    handles += [mpl.lines.Line2D([], [], marker="o", ls="", color="#8A94A3", ms=4, label="Other"),
                mpl.lines.Line2D([], [], marker="o", ls="", mfc="none", mec=GOLD, ms=6.5, label="Carryover flag")]
    ax.legend(handles=handles, fontsize=5.5, loc="lower right", handletextpad=.2)

    letter(fig, .515, .972, "B", "Score components")
    chosen = [next(r for r in rank if r["Cell_Type"] == n)
              for n in ("Monocytes", "Oligodendrocytes", "Oligodendrocyte Precursor Cells")]
    ax = blank(fig, [.515, .590, .475, .370])
    for x, name in zip((.55, .73, .91), ("Monocytes", "Oligoden-\ndrocytes", "OPCs")):
        ax.text(x, .915, name, fontsize=6.5, fontweight="bold", ha="center", va="center")
    lines = [("Rank", "global_rank", "{:.0f}"), ("Composite score", "composite_context_score", "{:.1f}"),
             ("Base score", "context_score", "{:.1f}"), ("Seed coverage", "seed_coverage", "{:.0%}"),
             ("Seed specificity", "seed_specificity", "{:.0%}"), ("Marker support", "marker_support", "{:.0%}"),
             ("Expanded-gene support", "expanded_support", "{:.0%}"),
             ("System relevance", "system_relevance_score", "{:.1f}"),
             ("Communication readiness", "communication_readiness_score", "{:.0f}")]
    for i, (name, key, fmt) in enumerate(lines):
        y = .835 - i * .087
        if i % 2 == 0:
            ax.axhspan(y - .04, y + .047, color="#F3F6F9", zorder=0)
        ax.text(.01, y, name, fontsize=6.5, va="center")
        for x, r in zip((.55, .73, .91), chosen):
            ax.text(x, y, fmt.format(r[key]), fontsize=6.8, ha="center", va="center",
                    fontweight="bold" if i < 2 else "normal")
    ax.text(.01, .02, f"Monocytes carry a possible blood-carryover flag. {len(rank)} contexts were scored.",
            fontsize=5.8, color=GREY)

    pairs_panel(fig)
    roles_panel(fig)
    save(fig, "Figure_5_recalculated", 4320)
    return {"contexts": len(rank), "chosen": [{k: r[k] for k in ("Cell_Type", "global_rank", "composite_context_score")}
                                              for r in chosen]}


if __name__ == "__main__":
    summary = {"figure1": figure1()}
    print(json.dumps(summary, default=float))
