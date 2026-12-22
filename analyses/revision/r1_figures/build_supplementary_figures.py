#!/usr/bin/env python3
"""Build publication-scale supplementary support figures for the EVd3x paper.

The figures generated here are intentionally infrastructural: they support the
main figures by showing which evidence sources were used, how EV cargo databases
relate to PubMed / EV-TRACK metadata, and how the Alzheimer case-study EV
evidence is distributed across sources and sample contexts.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import json

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
TABLE_DIR = HERE.parent / "supplementary_table_sources"
DATA_DIR = None
OUT_DIR = HERE.parents[1] / "figures" / "supplementary"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 11,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "figure.dpi": 220,
        "savefig.dpi": 300,
    }
)

PALETTE = {
    "identity": "#2454A6",
    "ev": "#128A8A",
    "target": "#8A5A20",
    "pathway": "#7C3AED",
    "disease": "#B91C1C",
    "cell": "#15803D",
    "communication": "#C2410C",
    "publication": "#334155",
}


def _alzheimers_label(value: object) -> str:
    """Category names are shown exactly as recorded."""
    return str(value) if pd.notna(value) else "Uncategorized"


def _split_sources(series: pd.Series) -> list[str]:
    values: list[str] = []
    for raw in series.dropna().astype(str):
        for source in raw.split(","):
            source = source.strip()
            if source:
                values.append(source)
    return values


def _save(fig: plt.Figure, name: str) -> None:
    for suffix in (".png", ".pdf"):
        fig.savefig(OUT_DIR / f"{name}{suffix}", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _clean(ax: plt.Axes) -> None:
    """Keep supplementary figure panels graph focused; legends carry prose."""
    ax.set_title("")
    ax.spines[["top", "right"]].set_visible(False)


def _panel_label(ax: plt.Axes, letter: str, x: float = -0.12, y: float = 1.06) -> None:
    """Stamp a bold A/B/C/D label in the upper-left corner of an axes."""
    ax.text(
        x, y, letter,
        transform=ax.transAxes,
        fontsize=14, fontweight="bold",
        ha="left", va="bottom",
    )


def _table(name: str) -> pd.DataFrame:
    return pd.read_csv(TABLE_DIR / name, sep="\t")


def _long_record_table(name: str, record_type: str) -> pd.DataFrame:
    df = _table(name)
    df = df[df["record_type"] == record_type]
    if df.empty:
        return pd.DataFrame()
    return (
        df.pivot_table(index="record_id", columns="field", values="value", aggfunc="first")
        .reset_index(drop=True)
        .rename_axis(None, axis=1)
    )


def _cell_lr_layer(layer: str) -> pd.DataFrame:
    df = _table("Table_S6_cell_context_communication_lr.tsv")
    return df[df["evidence_layer"] == layer].copy()


def _seed_state_table() -> pd.DataFrame:
    s2 = _table("Table_S2_case_study_seed_and_parameters.tsv")
    keep = {"direct_seed", "recommended_candidate", "expanded_target", "network_neighbor"}
    s2 = s2[s2["record_type"].isin(keep)]
    if s2.empty:
        return pd.DataFrame()
    return (
        s2.pivot_table(index=["record_type", "record_id"], columns="field", values="value", aggfunc="first")
        .reset_index()
        .rename_axis(None, axis=1)
    )


def build_source_role_matrix() -> None:
    sources = _long_record_table("Table_S1_resource_architecture_and_provenance.tsv", "source_database")
    tables = _long_record_table("Table_S1_resource_architecture_and_provenance.tsv", "canonical_table")
    role_columns = [
        ("identity", "Identity"),
        ("ev", "EV cargo / study metadata"),
        ("target", "miRNA target"),
        ("pathway", "Pathway"),
        ("disease", "Disease"),
        ("cell", "Cell / expression / localization"),
        ("communication", "Communication / PPI"),
    ]

    def roles_for(row: pd.Series) -> set[str]:
        name = row["source_database"].lower()
        role = row["role_in_evd3x"].lower()
        result: set[str] = set()
        if any(token in name for token in ["ensembl", "uniprot", "mirbase", "rnacentral"]):
            result.add("identity")
        if any(token in name for token in ["exocarta", "vesiclepedia", "svatlas", "ev-track"]):
            result.add("ev")
        if "target" in role:
            result.add("target")
        if "pathway" in role or name in {"gene ontology", "kegg", "reactome", "wikipathways"}:
            result.add("pathway")
        if "disease" in role or name in {"disgenet", "clinvar", "omim", "orphanet"}:
            result.add("disease")
        if any(token in role for token in ["cell", "expression", "localization", "marker"]):
            result.add("cell")
        if any(token in role for token in ["ligand", "receptor", "communication", "interaction"]):
            result.add("communication")
        if name == "string":
            result.add("communication")
        return result

    sources = sources.sort_values("source_database").reset_index(drop=True)
    matrix = np.zeros((len(sources), len(role_columns)))
    role_counts = defaultdict(int)
    for i, row in sources.iterrows():
        roles = roles_for(row)
        for j, (role_key, _) in enumerate(role_columns):
            if role_key in roles:
                matrix[i, j] = 1
                role_counts[role_key] += 1

    fig = plt.figure(figsize=(13.6, 10.4))
    grid = fig.add_gridspec(2, 2, width_ratios=[1.0, 2.6], height_ratios=[1.0, 1.05], wspace=0.30, hspace=0.40)
    ax_bar = fig.add_subplot(grid[0, 0])
    ax_tables = fig.add_subplot(grid[1, 0])
    ax_mat = fig.add_subplot(grid[:, 1])

    # Panel A: Lollipop chart of source counts per evidence role
    keys = [key for key, _ in role_columns]
    labels = [label for _, label in role_columns]
    counts = [role_counts[key] for key in keys]
    y_pos = np.arange(len(labels))
    for y, c, k in zip(y_pos, counts, keys):
        ax_bar.hlines(y, 0, c, color=PALETTE[k], linewidth=2.4, alpha=0.55)
        ax_bar.scatter(c, y, s=220, color=PALETTE[k], zorder=3, edgecolor="white", linewidth=1.2)
        ax_bar.text(c + 0.12, y, str(c), va="center", fontsize=8.5, fontweight="bold", color=PALETTE[k])
    ax_bar.set_yticks(y_pos)
    ax_bar.set_yticklabels(labels)
    ax_bar.set_xlabel("Number of source databases")
    ax_bar.set_xlim(0, max(counts) * 1.25)
    ax_bar.invert_yaxis()
    _clean(ax_bar)

    # Panel B: Treemap-style proportional rectangles for canonical table sizes (FIXED: numeric)
    table_top = tables.copy()
    table_top["rows_n"] = pd.to_numeric(table_top["row_count_current_file"], errors="coerce").fillna(0)
    table_top = table_top.sort_values("rows_n", ascending=False).head(10)
    n_tables = len(table_top)
    sizes = table_top["rows_n"].values
    names = table_top["dataset_id"].values
    log_sizes = np.log10(sizes + 1)
    norm_sizes = log_sizes / log_sizes.max()
    cmap = plt.cm.viridis_r
    ax_tables.set_xlim(0, 1)
    ax_tables.set_ylim(0, n_tables)
    for i, (name, size, ns) in enumerate(zip(names, sizes, norm_sizes)):
        y = n_tables - i - 1
        ax_tables.barh(y + 0.5, ns, height=0.78, color=cmap(0.2 + 0.7 * ns),
                       edgecolor="white", linewidth=0.8)
        if size >= 1e6:
            label = f"{size/1e6:.1f}M"
        elif size >= 1e3:
            label = f"{size/1e3:.0f}k"
        else:
            label = f"{int(size)}"
        ax_tables.text(ns + 0.012, y + 0.5, label, va="center", fontsize=7.6, fontweight="bold")
        ax_tables.text(0.012, y + 0.5, name, va="center", fontsize=7.4, color="white", fontweight="bold")
    ax_tables.set_yticks([])
    ax_tables.set_xticks([])
    ax_tables.set_xlabel("Relative table size (log10 normalized)")
    for spine in ax_tables.spines.values():
        spine.set_visible(False)

    ax_mat.axis("off")
    ax_mat.set_xlim(-1.55, 1.55)
    ax_mat.set_ylim(-1.40, 1.40)
    ax_mat.set_aspect("equal")
    role_angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, len(role_columns), endpoint=False)
    source_angles = np.linspace(np.pi / 2 + 0.08, np.pi / 2 + 2 * np.pi + 0.08, len(sources), endpoint=False)
    role_pos = {
        key: (0.40 * np.cos(angle), 0.40 * np.sin(angle))
        for (key, _), angle in zip(role_columns, role_angles)
    }
    source_pos = {
        row["source_database"]: (0.88 * np.cos(angle), 0.88 * np.sin(angle))
        for (_, row), angle in zip(sources.iterrows(), source_angles)
    }
    for _, row in sources.iterrows():
        source_name = row["source_database"]
        roles = roles_for(row)
        sx, sy = source_pos[source_name]
        for role in roles:
            rx, ry = role_pos[role]
            ax_mat.plot([sx, rx], [sy, ry], color=PALETTE[role], alpha=0.28, linewidth=0.9, zorder=1)
    for source_name, (sx, sy) in source_pos.items():
        ax_mat.scatter(sx, sy, s=42, color="#94a3b8", edgecolor="white", linewidth=0.8, zorder=3)
        # Horizontal labels around outer ring; alignment depends on side
        angle = np.arctan2(sy, sx)
        deg = np.degrees(angle)
        offset = 1.04
        lx, ly = offset * np.cos(angle), offset * np.sin(angle)
        if -85 <= deg <= 85:
            ha = "left"
        elif 95 <= deg <= 180 or -180 <= deg <= -95:
            ha = "right"
        else:
            ha = "center"
        ax_mat.text(lx, ly, source_name, fontsize=7.2, ha=ha, va="center",
                    color="#334155")
    short_role = {
        "identity": "ID",
        "ev": "EV",
        "target": "Target",
        "pathway": "Path",
        "disease": "Disease",
        "cell": "Cell",
        "communication": "Comm",
    }
    for key, label in role_columns:
        rx, ry = role_pos[key]
        ax_mat.scatter(rx, ry, s=1500, color=PALETTE[key], edgecolor="white", linewidth=2.0, zorder=4)
        # Short label inside the circle
        ax_mat.text(rx, ry, short_role[key],
                    ha="center", va="center", fontsize=9, fontweight="bold",
                    color="white", zorder=5)
    _panel_label(ax_bar, "A")
    _panel_label(ax_tables, "B")
    _panel_label(ax_mat, "C", x=-0.02, y=1.02)
    _save(fig, "sfig1_knowledgebase_role_matrix")


def build_ev_cargo_pubmed_evtrack_coverage() -> None:
    ev = pd.read_parquet(DATA_DIR / "ev_evidence.parquet")
    pubs = pd.read_parquet(DATA_DIR / "publication_details.parquet")
    pubs["PubMed_ID"] = pubs["PubMed_ID"].astype(str)
    tracked_pmids = set(
        pubs.loc[pubs["EV_Track_ID"].notna() & (pubs["EV_Track_ID"].astype(str) != ""), "PubMed_ID"].astype(str)
    )

    records = []
    for _, row in ev.iterrows():
        for source in str(row["Source_Database"]).split(","):
            source = source.strip()
            if source in {"ExoCarta", "Vesiclepedia", "SVAtlas"}:
                records.append(
                    {
                        "source": source,
                        "molecule": row["Molecule_Standard_ID"],
                        "pmid": str(row["PubMed_ID"]) if pd.notna(row["PubMed_ID"]) else "",
                        "type": row["Molecule_Type"],
                    }
                )
    split = pd.DataFrame(records)
    sources = ["Vesiclepedia", "ExoCarta", "SVAtlas"]

    summary = pd.DataFrame(
        {
            "source": sources,
            "evidence_rows": [int((split["source"] == s).sum()) for s in sources],
            "molecules": [split.loc[split["source"] == s, "molecule"].nunique() for s in sources],
            "pubmed": [split.loc[(split["source"] == s) & (split["pmid"] != "0"), "pmid"].nunique() for s in sources],
            "evtrack": [
                split.loc[(split["source"] == s) & (split["pmid"].isin(tracked_pmids)), "pmid"].nunique()
                for s in sources
            ],
        }
    )

    fig = plt.figure(figsize=(13.0, 8.4))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], wspace=0.42, hspace=0.45)
    ax_a = fig.add_subplot(grid[0, 0])
    ax_b = fig.add_subplot(grid[0, 1])
    ax_c = fig.add_subplot(grid[1, 0])
    ax_d = fig.add_subplot(grid[1, 1])

    # Panel A: Donut chart of EV evidence row distribution across sources
    cmap_a = plt.cm.viridis
    colors_a = [cmap_a(0.20 + 0.65 * i / max(len(sources) - 1, 1))
                for i in range(len(sources))]
    wedges, _ = ax_a.pie(summary["evidence_rows"].values, colors=colors_a, startangle=90,
                         wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2.0))
    total_a = int(summary["evidence_rows"].sum())
    ax_a.text(0, 0, f"{total_a:,}\nrows", ha="center", va="center",
              fontsize=11, fontweight="bold", color="#334155")
    ax_a.legend(wedges,
                [f"{s} ({v:,})" for s, v in zip(summary["source"], summary["evidence_rows"])],
                loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8,
                frameon=False, title="EV evidence")

    # Panel B: Scatter plot of rows vs unique molecules, sized by PubMed (sqrt scaled)
    bubble_sizes = 60 + 12 * np.sqrt(summary["pubmed"].astype(float))
    ax_b.scatter(summary["evidence_rows"], summary["molecules"],
                 s=bubble_sizes, c=colors_a,
                 edgecolor="white", linewidth=1.4, alpha=0.85, zorder=3)
    for _, r in summary.iterrows():
        ax_b.annotate(r["source"], (r["evidence_rows"], r["molecules"]),
                      xytext=(12, 12), textcoords="offset points",
                      fontsize=8.5, fontweight="bold", color="#334155")
    ax_b.set_xscale("log")
    ax_b.set_yscale("log")
    ax_b.set_xlim(min(summary["evidence_rows"]) * 0.30,
                  max(summary["evidence_rows"]) * 6.0)
    ax_b.set_ylim(min(summary["molecules"]) * 0.30,
                  max(summary["molecules"]) * 6.0)
    ax_b.set_xlabel("EV evidence rows (log)")
    ax_b.set_ylabel("Unique molecules (log)")
    # Bubble-size legend (smaller, sqrt-scaled to match data scaling)
    for legend_v in [50, 200, 400]:
        ax_b.scatter([], [], s=60 + 12 * np.sqrt(legend_v), color="#94a3b8",
                     edgecolor="white", label=f"{legend_v} PubMed")
    ax_b.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), fontsize=7,
                frameon=False, title="Bubble = PubMed", labelspacing=1.0,
                handletextpad=1.2)
    _clean(ax_b)

    # Panel C: Lollipop chart of PubMed-linked studies per source
    src_sorted = summary.sort_values("pubmed")
    y_c = np.arange(len(src_sorted))
    for yi, (_, r), color in zip(y_c, src_sorted.iterrows(), colors_a):
        ax_c.hlines(yi, 0, r["pubmed"], color=color, linewidth=2.5, alpha=0.6)
        ax_c.scatter(r["pubmed"], yi, s=200, color=color,
                     edgecolor="white", linewidth=1.5, zorder=3)
        ax_c.text(r["pubmed"] + max(src_sorted["pubmed"]) * 0.025, yi,
                  f"{int(r['pubmed'])}", va="center",
                  fontsize=9, fontweight="bold", color=color)
    ax_c.set_yticks(y_c)
    ax_c.set_yticklabels(src_sorted["source"], fontsize=9)
    ax_c.set_xlabel("PubMed-linked studies")
    ax_c.set_xlim(0, max(src_sorted["pubmed"]) * 1.18)
    _clean(ax_c)

    # Panel D: Funnel showing PubMed → EV-TRACK conversion per source
    src_sorted_d = summary.sort_values("pubmed", ascending=False).reset_index(drop=True)
    bar_h = 0.36
    max_pm = max(src_sorted_d["pubmed"])
    for i, (_, r) in enumerate(src_sorted_d.iterrows()):
        y_top = len(src_sorted_d) - i - 1 + bar_h / 2
        y_bot = len(src_sorted_d) - i - 1 - bar_h / 2
        # PubMed bar (lighter)
        ax_d.barh(y_top, r["pubmed"], height=bar_h * 0.95, color=colors_a[i],
                  alpha=0.35, edgecolor="white", linewidth=0.8)
        ax_d.text(r["pubmed"] + max_pm * 0.02, y_top, f"PubMed: {int(r['pubmed'])}",
                  va="center", fontsize=7.5, color="#475569")
        # EV-TRACK overlay (saturated)
        ax_d.barh(y_bot, r["evtrack"], height=bar_h * 0.95, color=colors_a[i],
                  alpha=0.95, edgecolor="white", linewidth=0.8)
        pct = 100 * r["evtrack"] / r["pubmed"] if r["pubmed"] else 0
        ax_d.text(max(r["evtrack"], max_pm * 0.10) + max_pm * 0.02, y_bot,
                  f"EV-TRACK: {int(r['evtrack'])} ({pct:.0f}%)",
                  va="center", fontsize=7.5, fontweight="bold", color=colors_a[i])
    ax_d.set_yticks(range(len(src_sorted_d)))
    ax_d.set_yticklabels(src_sorted_d["source"][::-1], fontsize=9)
    ax_d.set_xlabel("Studies (PubMed total → EV-TRACK overlay)")
    ax_d.set_xlim(0, max_pm * 1.85)
    _clean(ax_d)

    _panel_label(ax_a, "A", x=-0.05, y=1.04)
    _panel_label(ax_b, "B")
    _panel_label(ax_c, "C")
    _panel_label(ax_d, "D")
    _save(fig, "sfig2_ev_cargo_pubmed_evtrack_coverage")


def build_case_study_pubmed_support() -> None:
    case = _table("Table_S3_ev_evidence_export.tsv")
    case["PubMed_ID"] = case["PubMed_ID"].fillna(0).astype(int).astype(str)
    case_valid = case[case["PubMed_ID"] != "0"].copy()

    source_counts = case["Source_Database"].value_counts().sort_values(ascending=True)
    pmid_counts = case_valid.groupby("Source_Database")["PubMed_ID"].nunique().sort_values(ascending=True)
    sample_counts = case_valid["Sample_Type"].fillna("not reported").value_counts().head(10).sort_values(ascending=True)
    molecule_counts = case_valid.groupby("Molecule_Type")["Molecule_Standard_ID"].nunique().sort_values(ascending=True)

    fig = plt.figure(figsize=(13.0, 8.4))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], wspace=0.42, hspace=0.45)
    ax1 = fig.add_subplot(grid[0, 0])
    ax2 = fig.add_subplot(grid[0, 1])
    ax3 = fig.add_subplot(grid[1, 0])
    ax4 = fig.add_subplot(grid[1, 1])

    # Panel A: Stacked proportional bar with EXTERNAL labels (avoids overflow)
    ax1.axis("off")
    ax1.set_xlim(0, 1)
    ax1.set_ylim(0, 1)
    total_a = int(source_counts.sum())
    cmap_a = plt.cm.viridis
    sc_sorted = source_counts.sort_values(ascending=False)
    n_seg = len(sc_sorted)
    seg_colors = [cmap_a(0.15 + 0.70 * i / max(n_seg - 1, 1)) for i in range(n_seg)]
    cumulative = 0.0
    legend_lines = []
    for i, ((name, val), color) in enumerate(zip(sc_sorted.items(), seg_colors)):
        frac = val / total_a if total_a else 0
        ax1.add_patch(plt.Rectangle((cumulative, 0.45), frac, 0.32,
                                    color=color, ec="white", linewidth=2.0))
        # Inline percentage label only if segment is wide enough
        if frac >= 0.10:
            ax1.text(cumulative + frac / 2, 0.61,
                     f"{100*frac:.0f}%",
                     ha="center", va="center", fontsize=10,
                     color="white", fontweight="bold")
        cumulative += frac
        legend_lines.append((color, name, val, frac))
    ax1.text(0.5, 0.86, f"647-row Alzheimer EV evidence export",
             ha="center", fontsize=10.5, fontweight="bold", color="#334155")
    # Legend rows below the bar
    legend_y = 0.30
    for j, (color, name, val, frac) in enumerate(legend_lines):
        col = j % 2
        row = j // 2
        lx = 0.05 + col * 0.50
        ly = legend_y - row * 0.11
        ax1.add_patch(plt.Rectangle((lx, ly - 0.03), 0.04, 0.06,
                                    color=color, ec="white", linewidth=1.0))
        ax1.text(lx + 0.06, ly, f"{name}: {int(val):,} ({100*frac:.0f}%)",
                 va="center", fontsize=8.5, color="#1f2937")

    # Panel B: Lollipop ranked PubMed IDs per source
    pmid_sorted = pmid_counts.sort_values()
    y_b = np.arange(len(pmid_sorted))
    cmap_b = plt.cm.plasma
    for yi, (name, v) in zip(y_b, pmid_sorted.items()):
        c = cmap_b(0.20 + 0.65 * yi / max(len(pmid_sorted) - 1, 1))
        ax2.hlines(yi, 0, v, color=c, linewidth=2.5, alpha=0.6)
        ax2.scatter(v, yi, s=180, color=c, edgecolor="white", linewidth=1.5, zorder=3)
        ax2.text(v + max(pmid_sorted) * 0.02, yi, f"{int(v)}",
                 va="center", fontsize=8.5, fontweight="bold", color=c)
    ax2.set_yticks(y_b)
    ax2.set_yticklabels(pmid_sorted.index, fontsize=8.5)
    ax2.set_xlabel("Distinct PubMed IDs per source")
    ax2.set_xlim(0, max(pmid_sorted) * 1.18)
    _clean(ax2)

    # Panel C: Sorted lollipop with cell-context badges (avoids treemap label crowding)
    sc = sample_counts.sort_values(ascending=True)
    cmap_c = plt.cm.cividis
    y_c = np.arange(len(sc))
    max_c = sc.max() if len(sc) else 1
    sqrt_c = np.sqrt(sc.values)
    max_sqrt_c = sqrt_c.max() if len(sqrt_c) else 1
    for yi, (name, val), sv in zip(y_c, sc.items(), sqrt_c):
        norm = val / max_c
        c = cmap_c(0.20 + 0.65 * norm)
        ax3.hlines(yi, 0, sv, color=c, linewidth=2.6, alpha=0.7)
        ax3.scatter(sv, yi, s=220, color=c, edgecolor="white", linewidth=1.4, zorder=3)
        ax3.text(sv, yi, str(int(val)),
                 ha="center", va="center", color="white",
                 fontsize=8, fontweight="bold", zorder=4)
    ax3.set_yticks(y_c)
    ax3.set_yticklabels(sc.index, fontsize=8)
    ax3.set_xticks([])
    ax3.set_xlim(0, max_sqrt_c * 1.18)
    ax3.set_xlabel("Top sample contexts (sqrt-scaled)")
    _clean(ax3)

    # Panel D: Donut of molecule classes
    mc_sorted = molecule_counts.sort_values(ascending=False)
    cmap_d = plt.cm.Set2
    colors_d = [cmap_d(i) for i in range(len(mc_sorted))]
    wedges, _ = ax4.pie(mc_sorted.values, colors=colors_d, startangle=90,
                        wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2.0))
    ax4.text(0, 0, f"{int(mc_sorted.sum())}\nmolecules",
             ha="center", va="center", fontsize=11, fontweight="bold", color="#334155")
    ax4.legend(wedges, [f"{n} ({v})" for n, v in mc_sorted.items()],
               loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8.5,
               frameon=False, title="Molecule class")

    _panel_label(ax1, "A", x=-0.02, y=1.02)
    _panel_label(ax2, "B")
    _panel_label(ax3, "C", x=-0.02, y=1.02)
    _panel_label(ax4, "D", x=-0.05, y=1.04)
    _save(fig, "sfig3_case_study_pubmed_support")


def build_section_support_map() -> None:
    support_links = {
        "Fig. 1": {"S1", "S2", "S8", "S9"},
        "Fig. 2": {"S3", "S9"},
        "Fig. 3": {"S4", "S9", "S10"},
        "Fig. 4": {"S2", "S5", "S7", "S8", "S9"},
        "Fig. 5": {"S6", "S9"},
        "Fig. 6": {"S6", "S7", "S9"},
    }
    export_counts = {
        "S3 EV evidence": len(_table("Table_S3_ev_evidence_export.tsv")),
        "S4 disease": len(_table("Table_S4_disease_association_export.tsv")),
        "S5 pathways": len(_table("Table_S5_pathway_membership_export.tsv")),
        "S6 cell context": len(_cell_lr_layer("cell_context")),
        "S6 communication": len(_cell_lr_layer("communication_summary")),
        "S6 LR evidence": len(_cell_lr_layer("ligand_receptor")),
        "S7 STRING/PPI": len(_table("Table_S7_ppi_bridge_evidence.tsv")),
    }

    boundaries = _table("Table_S9_boundaries_claim_support.tsv")
    boundaries = boundaries[boundaries["record_type"] == "interpretation_boundary"].copy()

    fig = plt.figure(figsize=(13.4, 8.6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], width_ratios=[1.05, 1.0], hspace=0.42, wspace=0.34)
    ax_matrix = fig.add_subplot(grid[0, :])
    ax_bar = fig.add_subplot(grid[1, 0])
    ax_bound = fig.add_subplot(grid[1, 1])
    figure_labels = list(support_links)
    short_labels = {f"Fig. {i}": f"F{i}" for i in range(1, 7)}
    table_labels = [f"S{i}" for i in range(1, 11)]
    ax_matrix.axis("off")
    ax_matrix.set_xlim(-0.04, 1.04)
    ax_matrix.set_ylim(-0.12, 1.20)
    fig_x = np.linspace(0.10, 0.90, len(figure_labels))
    table_x = np.linspace(0.05, 0.95, len(table_labels))
    fig_pos = {label: (x, 0.78) for label, x in zip(figure_labels, fig_x)}
    table_pos = {label: (x, 0.18) for label, x in zip(table_labels, table_x)}
    colors = ["#2454A6", "#128A8A", "#B91C1C", "#7C3AED", "#15803D", "#C2410C"]
    # Section header rows
    ax_matrix.text(0.5, 1.10, "Main figures", ha="center", fontsize=10, fontweight="bold", color="#475569")
    ax_matrix.text(0.5, -0.05, "Supplementary tables", ha="center", fontsize=10, fontweight="bold", color="#475569")
    for i, fig_label in enumerate(figure_labels):
        fx, fy = fig_pos[fig_label]
        for table in support_links[fig_label]:
            tx, ty = table_pos[table]
            ax_matrix.plot([fx, tx], [fy, ty], color=colors[i], alpha=0.42, linewidth=2.2, zorder=2)
    for i, fig_label in enumerate(figure_labels):
        fx, fy = fig_pos[fig_label]
        # Larger circles + short labels (F1..F6) to keep text inside
        ax_matrix.scatter(fx, fy, s=1700, color=colors[i], edgecolor="white", linewidth=2.2, zorder=3)
        ax_matrix.text(fx, fy, short_labels[fig_label], ha="center", va="center",
                       color="white", fontsize=12.5, fontweight="bold", zorder=4)
        # Full name label above the circle, with extra clearance
        ax_matrix.text(fx, fy + 0.16, fig_label, ha="center", va="bottom",
                       color=colors[i], fontsize=8.5, fontweight="bold", zorder=4)
    for table in table_labels:
        tx, ty = table_pos[table]
        ax_matrix.scatter(tx, ty, s=900, color="#334155", edgecolor="white", linewidth=1.5, zorder=3)
        ax_matrix.text(tx, ty, table, ha="center", va="center",
                       color="white", fontsize=10.0, fontweight="bold", zorder=4)

    # Panel B: Bubble plot of supplementary table export sizes (log) — replaces bars
    labels = list(export_counts.keys())
    values = list(export_counts.values())
    order = np.argsort(values)[::-1]
    sorted_labels = [labels[i] for i in order]
    sorted_values = [values[i] for i in order]
    cmap_b = plt.cm.viridis
    log_v = np.log10(np.array(sorted_values) + 1)
    # Smaller, more uniform bubbles to avoid overlap with value labels
    sizes = 120 + 380 * (log_v - log_v.min()) / max(log_v.max() - log_v.min(), 0.1)
    y_b = np.arange(len(sorted_labels))[::-1]
    ax_bar.set_ylim(-0.8, len(sorted_labels) - 0.2)
    for yi, lbl, v, sz in zip(y_b, sorted_labels, sorted_values, sizes):
        ax_bar.scatter(v, yi, s=sz, color=cmap_b(0.20 + 0.65 * (np.log10(v + 1) - log_v.min()) / max(log_v.max() - log_v.min(), 0.1)),
                       edgecolor="white", linewidth=1.4, alpha=0.85, zorder=3)
        ax_bar.text(v * 1.55, yi, f"{v:,}", ha="left", va="center",
                    fontsize=8, fontweight="bold", color="#1f2937")
    ax_bar.set_xscale("log")
    ax_bar.set_yticks(y_b)
    ax_bar.set_yticklabels(sorted_labels, fontsize=8.5)
    ax_bar.set_xlabel("Export rows (log scale, bubble size = magnitude)")
    ax_bar.set_xlim(min(sorted_values) * 0.4, max(sorted_values) * 6.0)
    _clean(ax_bar)

    # Panel C: Reporting depth as horizontal stripe bands grouped by intensity
    boundary_scores = (
        boundaries.assign(report_fields=boundaries["recommended_reporting"].fillna("").str.count(",") + 1)
        .set_index("module")["report_fields"]
        .sort_values(ascending=False)
    )
    cmap_c = plt.cm.Reds
    max_score = boundary_scores.max()
    y_c = np.arange(len(boundary_scores))[::-1]
    for yi, (mod, score) in zip(y_c, boundary_scores.items()):
        intensity = score / max_score
        # Draw a stripe of dots representing each reporting field
        for k in range(int(score)):
            ax_bound.scatter(k + 0.5, yi, s=170, color=cmap_c(0.30 + 0.55 * intensity),
                             edgecolor="white", linewidth=1.0, zorder=3)
        ax_bound.text(int(score) + 0.6, yi, f"{int(score)} field{'s' if score != 1 else ''}",
                      va="center", fontsize=7.5, fontweight="bold",
                      color=cmap_c(0.50 + 0.45 * intensity))
    ax_bound.set_yticks(y_c)
    ax_bound.set_yticklabels(boundary_scores.index, fontsize=8)
    ax_bound.set_xlim(-0.4, max_score + 4.5)
    ax_bound.set_xticks([])
    ax_bound.set_xlabel("Required reporting fields per module")
    for spine in ax_bound.spines.values():
        spine.set_visible(False)

    _panel_label(ax_matrix, "A", x=-0.01, y=1.0)
    _panel_label(ax_bar, "B")
    _panel_label(ax_bound, "C")
    _save(fig, "sfig4_section_export_support_map")


def build_cross_module_case_study_summary() -> None:
    pathways = _table("Table_S5_pathway_membership_export.tsv")
    diseases = _table("Table_S4_disease_association_export.tsv")
    cells = _cell_lr_layer("cell_context")
    comm = _cell_lr_layer("communication_summary")

    fig = plt.figure(figsize=(15.4, 8.8))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05], wspace=0.95, hspace=0.55)
    ax1 = fig.add_subplot(grid[0, 0])
    ax2 = fig.add_subplot(grid[0, 1])
    ax3 = fig.add_subplot(grid[1, 0])
    ax4 = fig.add_subplot(grid[1, 1])

    # Panel A: Pathway category — donut chart for proportional view
    pathway_counts = (
        pathways["Pathway_Category"]
        .map(_alzheimers_label)
        .fillna("Uncategorized")
        .value_counts()
        .head(8)
    )
    cmap = plt.cm.viridis
    colors_a = [cmap(0.15 + 0.75 * i / max(len(pathway_counts) - 1, 1))
                for i in range(len(pathway_counts))]
    wedges, _ = ax1.pie(pathway_counts.values, colors=colors_a, startangle=90,
                        radius=0.85,
                        wedgeprops=dict(width=0.36, edgecolor="white", linewidth=1.5))
    ax1.text(0, 0, f"{int(pathway_counts.sum()):,}\nrows",
             ha="center", va="center", fontsize=11, fontweight="bold", color="#334155")
    ax1.legend(wedges, [f"{n} ({v})" for n, v in pathway_counts.items()],
               loc="upper left", bbox_to_anchor=(1.05, 1.0), fontsize=7.5,
               frameon=False, title="Pathway category", title_fontsize=8.5,
               labelspacing=0.8)

    # Panel B: Disease source — slope chart / horizontal stem with values right-aligned
    source_counts = diseases["Source"].fillna("not reported").value_counts().head(10)
    source_counts = source_counts.sort_values(ascending=False)
    y = np.arange(len(source_counts))
    cmap_b = plt.cm.Reds
    norm_b = source_counts.values / source_counts.max()
    sqrt_v = np.sqrt(source_counts.values)
    max_sqrt = sqrt_v.max()
    # Reserve a left padding region so y-tick labels don't kiss the dots
    pad = max_sqrt * 0.12
    for yi, (name, v), nv, sv in zip(y, source_counts.items(), norm_b, sqrt_v):
        c = cmap_b(0.35 + 0.55 * nv)
        ax2.hlines(yi, pad, pad + sv, color=c, linewidth=3, alpha=0.7)
        ax2.scatter(pad + sv, yi, s=160, color=c, edgecolor="white", linewidth=1.4, zorder=3)
    ax2.set_yticks(y)
    ax2.set_yticklabels(source_counts.index, fontsize=8.5)
    ax2.tick_params(axis="y", pad=6)
    ax2.set_xticks([])
    ax2.set_xlim(0, pad + max_sqrt * 1.45)
    ax2.set_xlabel("Disease association rows (sqrt-scaled, value labels)")
    for yi, v, sv in zip(y, source_counts.values, sqrt_v):
        ax2.text(pad + sv + max_sqrt * 0.04, yi, f"{v:,}", va="center",
                 ha="left", fontsize=8, fontweight="bold", color="#7F1D1D")
    ax2.invert_yaxis()
    _clean(ax2)

    # Panel C: System × distinct cell types — sunburst-style nested bars showing system breadth
    cell_full = cells.copy()
    cell_full["System"] = cell_full["System"].fillna("Other")
    cell_full["Cell_Type"] = cell_full["Cell_Type"].fillna("Uncategorized")
    # Distinct cell types per system (NOT row counts — fixes uniform-24 issue)
    sys_cells = (
        cell_full.groupby("System")["Cell_Type"].nunique()
        .sort_values(ascending=True)
    )
    # Pick top 8 systems by cell-type breadth
    sys_cells = sys_cells.tail(8)
    cmap_c = plt.cm.YlGn
    y_c = np.arange(len(sys_cells))
    max_v = max(sys_cells.values) if len(sys_cells) else 1
    for yi, (sys, n_cells) in zip(y_c, sys_cells.items()):
        color = cmap_c(0.30 + 0.55 * n_cells / max_v)
        # Outer bar = total
        ax3.barh(yi, n_cells, height=0.62, color=color,
                 edgecolor="white", linewidth=1.2)
        # Inner bar = "core" (square root scaled to highlight contribution)
        inner = max(int(np.sqrt(n_cells) * 1.5), 1)
        # Cell-type count badge
        ax3.text(n_cells + max_v * 0.03, yi, f"{n_cells} cell types",
                 va="center", fontsize=8, fontweight="bold", color="#1f5c1f")
    ax3.set_yticks(y_c)
    ax3.set_yticklabels(sys_cells.index, fontsize=8.5)
    ax3.set_xlabel("Distinct cell types available per system")
    ax3.set_xlim(0, max_v * 1.45)
    _clean(ax3)

    # Panel D: Communication query roles — paired horizontal bar with proportional split
    query_counts = comm["query_role"].fillna("not reported").value_counts()
    total = query_counts.sum() or 1
    colors_d = ["#C2410C", "#7C3AED", "#475569", "#15803D"][:len(query_counts)]
    cumulative = 0
    for label, val, color in zip(query_counts.index, query_counts.values, colors_d):
        ax4.barh(0, val, left=cumulative, height=0.55, color=color,
                 edgecolor="white", linewidth=2.0, label=f"{label} ({val})")
        # Inline percentage label
        pct = 100 * val / total
        if pct >= 5:
            ax4.text(cumulative + val / 2, 0, f"{pct:.0f}%", ha="center", va="center",
                     color="white", fontsize=9, fontweight="bold")
        cumulative += val
    ax4.set_xlim(0, cumulative)
    ax4.set_ylim(-0.7, 0.7)
    ax4.set_yticks([])
    ax4.set_xlabel(f"Communication rows ({int(total):,} total)")
    ax4.legend(loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=len(query_counts),
               frameon=False, fontsize=8)
    _clean(ax4)

    _clean(ax1)
    _panel_label(ax1, "A", x=-0.05, y=1.02)
    _panel_label(ax2, "B")
    _panel_label(ax3, "C")
    _panel_label(ax4, "D")
    _save(fig, "sfig5_cross_module_case_study_summary")


def build_agent_training_grounding() -> None:
    s8 = _table("Table_S8_agent_corpus_model_metadata.tsv")
    s14 = s8[s8["record_type"] == "agent_corpus"].set_index("field")["value"]
    s15 = s8[s8["record_type"] == "model_metadata"].set_index("field")["value"]
    intent_counts = json.loads(s14["single_turn_counts_by_category"])
    layer_counts = json.loads(s14["layers"])
    stress_counts = json.loads(s14["eval_stress_profile_counts"])

    fig = plt.figure(figsize=(14.0, 9.4))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], wspace=0.55, hspace=0.55)
    ax1 = fig.add_subplot(grid[0, 0], projection="polar")
    ax2 = fig.add_subplot(grid[0, 1])
    ax3 = fig.add_subplot(grid[1, 0])
    ax4 = fig.add_subplot(grid[1, 1])

    # Panel A: Polar bar chart for intent categories
    top_intents = pd.Series(intent_counts).sort_values(ascending=False).head(10)
    n = len(top_intents)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False)
    width = 2 * np.pi / n * 0.80
    cmap_a = plt.cm.viridis
    norm_a = top_intents.values / top_intents.max()
    bars = ax1.bar(angles, top_intents.values, width=width,
                   color=[cmap_a(0.15 + 0.7 * v) for v in norm_a],
                   edgecolor="white", linewidth=1.2)
    # Tight inner radius for bars; reserve outer space for value tips and category labels
    max_v = top_intents.max()
    ax1.set_ylim(0, max_v * 1.85)
    # Value labels at bar tips
    for a, v in zip(angles, top_intents.values):
        ax1.text(a, v + max_v * 0.05, str(int(v)), ha="center", va="center",
                 fontsize=7, fontweight="bold", color="#1f2937")
    # Category labels on outer ring, NOT rotated for readability, alignment by quadrant
    ax1.set_xticks([])
    for a, name in zip(angles, top_intents.index):
        deg = np.degrees(a) % 360
        if 350 <= deg or deg <= 10:
            ha, va = "left", "center"
        elif 10 < deg <= 80:
            ha, va = "left", "bottom"
        elif 80 < deg <= 100:
            ha, va = "center", "bottom"
        elif 100 < deg <= 170:
            ha, va = "right", "bottom"
        elif 170 < deg <= 190:
            ha, va = "right", "center"
        elif 190 < deg <= 260:
            ha, va = "right", "top"
        elif 260 < deg <= 280:
            ha, va = "center", "top"
        else:
            ha, va = "left", "top"
        ax1.text(a, max_v * 1.55, name, ha=ha, va=va,
                 fontsize=7.5, fontweight="bold", color="#334155")
    ax1.set_yticks([])
    ax1.spines["polar"].set_visible(False)
    ax1.set_title("Intent categories (single-turn examples)", fontsize=9, pad=30)

    # Panel B: Treemap-style nested rectangles for corpus layers
    top_layers = pd.Series(layer_counts).sort_values(ascending=False).head(8)
    total_l = top_layers.sum()
    cmap_b = plt.cm.cividis
    ax2.set_xlim(0, 1)
    ax2.set_ylim(0, 1)
    ax2.axis("off")
    # Simple squarified-ish layout: greedy row packing
    x = 0.0
    y = 0.0
    row_h = 0.0
    row_items: list = []
    layout = []
    remaining = 1.0  # row width budget
    for name, val in top_layers.items():
        frac = val / total_l
        # For simplicity, lay out as rows of 4 items
        row_items.append((name, frac))
    # Lay out as 4x2 grid weighted
    for i, (name, frac) in enumerate(row_items):
        col = i % 4
        row = i // 4
        w = 0.25
        h = 0.5
        # weight each cell by its fraction
        weight = frac / sum(f for _, f in row_items[row * 4:(row + 1) * 4]) if (row + 1) * 4 <= len(row_items) or row * 4 < len(row_items) else 1
        layout.append((col * 0.25, 1 - (row + 1) * 0.5, 0.25, 0.5, name, frac))
    # Adjust widths in each row by relative size
    for row in range(2):
        row_slice = [it for it in layout if abs(it[1] - (1 - (row + 1) * 0.5)) < 1e-3]
        if not row_slice:
            continue
        total_frac = sum(it[5] for it in row_slice)
        cx = 0.0
        for it in row_slice:
            new_w = it[5] / total_frac if total_frac > 0 else it[2]
            idx = layout.index(it)
            layout[idx] = (cx, it[1], new_w, it[3], it[4], it[5])
            cx += new_w
    for (rx, ry, rw, rh, name, frac) in layout:
        c = cmap_b(0.15 + 0.7 * frac / max(it[5] for it in layout))
        ax2.add_patch(plt.Rectangle((rx, ry), rw, rh, color=c,
                                    ec="white", linewidth=2.0))
        ax2.text(rx + rw / 2, ry + rh / 2 + 0.03, name.replace("_", "\n"),
                 ha="center", va="center", fontsize=7.5,
                 color="white" if frac > 0.10 else "#1f2937", fontweight="bold")
        val = int(round(frac * total_l))
        ax2.text(rx + rw / 2, ry + rh / 2 - 0.07, f"{val:,}", ha="center", va="center",
                 fontsize=7, color="white" if frac > 0.10 else "#475569")
    ax2.set_title("Knowledge graph corpus layers", fontsize=9)

    # Panel C: Configuration "stat card" with iconography (no bars)
    ax3.axis("off")
    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 1)
    config_items = [
        ("Train rows", f"{int(float(s15.get('train_rows', 0))):,}", "#2454A6"),
        ("Eval rows", f"{int(float(s15.get('eval_rows', 0))):,}", "#7C3AED"),
        ("Epochs", str(int(float(s15.get("epochs", 0)))), "#475569"),
        ("LoRA rank", str(int(float(s15.get("lora_rank", 16)))), "#C2410C"),
        ("LoRA alpha", str(int(float(s15.get("lora_alpha", 32)))), "#0f766e"),
        ("Max seq len", str(int(float(s15.get("max_seq_length", 2048)))), "#B91C1C"),
    ]
    for i, (label, val, color) in enumerate(config_items):
        col = i % 3
        row = i // 3
        cx = 0.07 + col * 0.32
        cy = 0.62 - row * 0.45
        ax3.add_patch(plt.Rectangle((cx, cy), 0.28, 0.32, color=color,
                                    ec="white", linewidth=2.0, alpha=0.15))
        ax3.add_patch(plt.Rectangle((cx, cy), 0.28, 0.32, fill=False, ec=color, linewidth=1.6))
        ax3.text(cx + 0.14, cy + 0.21, val, ha="center", va="center",
                 fontsize=14, fontweight="bold", color=color)
        ax3.text(cx + 0.14, cy + 0.06, label, ha="center", va="center",
                 fontsize=8, color="#334155")
    ax3.set_title("QLoRA training configuration", fontsize=9, y=0.98)

    # Panel D: Donut chart for evaluation stress profiles
    stress_series = pd.Series(stress_counts)
    cmap_d = plt.cm.Set2
    colors_d = [cmap_d(i) for i in range(len(stress_series))]
    wedges, _ = ax4.pie(stress_series.values, colors=colors_d, startangle=90,
                        wedgeprops=dict(width=0.40, edgecolor="white", linewidth=2.0))
    ax4.text(0, 0, f"{int(stress_series.sum())}\nprompts",
             ha="center", va="center", fontsize=11, fontweight="bold", color="#334155")
    ax4.legend(wedges, [f"{n} ({v})" for n, v in stress_series.items()],
               loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8,
               frameon=False, title="Eval profile")
    ax4.set_title("Evaluation stress profile mix", fontsize=9)

    _panel_label(ax1, "A", x=-0.10, y=1.10)
    _panel_label(ax2, "B", x=-0.02, y=1.04)
    _panel_label(ax3, "C", x=-0.02, y=1.04)
    _panel_label(ax4, "D", x=-0.05, y=1.04)
    _save(fig, "sfig6_agent_training_grounding_summary")


def build_main_figure_robustness_panels() -> None:
    """sfig7: per-source breakdowns and threshold sensitivity backing Figs 3-6."""
    pathways = _table("Table_S5_pathway_membership_export.tsv")
    diseases = _table("Table_S4_disease_association_export.tsv")
    lr = _cell_lr_layer("ligand_receptor")
    ppi = _table("Table_S7_ppi_bridge_evidence.tsv")

    fig = plt.figure(figsize=(13.0, 8.6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], wspace=0.42, hspace=0.45)
    ax_a = fig.add_subplot(grid[0, 0])
    ax_b = fig.add_subplot(grid[0, 1])
    ax_c = fig.add_subplot(grid[1, 0])
    ax_d = fig.add_subplot(grid[1, 1])

    # Panel A: Pathway sources as donut + ranked annotations (replaces bars)
    src_counts = (
        pathways["Pathway_Source"].fillna("Unknown").value_counts()
    )
    cmap_a = plt.cm.Purples
    n_sources_a = len(src_counts)
    colors_a = [cmap_a(0.40 + 0.50 * i / max(n_sources_a - 1, 1))
                for i in range(n_sources_a)][::-1]
    wedges, _ = ax_a.pie(src_counts.values, colors=colors_a, startangle=90,
                         wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2.0))
    ax_a.text(0, 0, f"{int(src_counts.sum()):,}\nrows", ha="center", va="center",
              fontsize=11, fontweight="bold", color="#334155")
    ax_a.legend(wedges, [f"{n} ({v:,})" for n, v in src_counts.items()],
                loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8.5,
                frameon=False, title="Pathway source")

    # Panel B: LR sources — slope-weighted lollipop (sqrt-scaled)
    lr_sources: list[str] = []
    for raw in lr["sources"].dropna().astype(str):
        for s in raw.replace(";", ",").split(","):
            s = s.strip()
            if s:
                lr_sources.append(s)
    lr_src_counts = pd.Series(lr_sources).value_counts().head(10).sort_values(ascending=False)
    sqrt_b = np.sqrt(lr_src_counts.values)
    max_sqrt_b = sqrt_b.max() if len(sqrt_b) else 1
    cmap_b_sf7 = plt.cm.Greens
    norm_b = lr_src_counts.values / lr_src_counts.max()
    y_b = np.arange(len(lr_src_counts))
    for yi, (name, v), nv, sv in zip(y_b, lr_src_counts.items(), norm_b, sqrt_b):
        c = cmap_b_sf7(0.40 + 0.50 * nv)
        ax_b.hlines(yi, 0, sv, color=c, linewidth=2.8, alpha=0.7)
        ax_b.scatter(sv, yi, s=140, color=c, edgecolor="white", linewidth=1.4, zorder=3)
        ax_b.text(sv + max_sqrt_b * 0.04, yi, f"{int(v)}",
                  va="center", fontsize=8, fontweight="bold", color="#15803D")
    ax_b.set_yticks(y_b)
    ax_b.set_yticklabels(lr_src_counts.index, fontsize=8)
    ax_b.set_xticks([])
    ax_b.set_xlim(0, max_sqrt_b * 1.40)
    ax_b.set_xlabel("LR rows per source (sqrt-scaled)")
    ax_b.invert_yaxis()
    _clean(ax_b)

    # Panel C: STRING combined_score distribution + thresholds backing Fig 6
    scores = ppi["combined_score"].dropna().astype(float)
    ax_c.hist(scores, bins=30, color="#C2410C", edgecolor="white")
    for thr, color in [(400, "#94a3b8"), (700, "#0f172a"), (900, "#94a3b8")]:
        ax_c.axvline(thr, color=color, linestyle="--", linewidth=1.2)
    ax_c.set_xlabel("STRING combined score")
    ax_c.set_ylabel("Edges")
    _clean(ax_c)

    # Panel D: rows by source, split by whether they come from the query gene / query miRNAs
    assoc = diseases.copy()
    direct = assoc["Gene_Symbol"].astype(str).str.upper().eq("PSEN1") | assoc["evidence_entity_type"].astype(str).str.lower().eq("mirna")
    pivot = pd.crosstab(assoc["Source"], np.where(direct, "query", "other"))
    pivot = pivot.loc[pivot.sum(axis=1).sort_values().tail(8).index]
    y = np.arange(len(pivot))
    ax_d.barh(y, pivot["query"], height=0.65, color="#2454A6", label="PSEN1 or query miRNA")
    ax_d.barh(y, pivot["other"], left=pivot["query"], height=0.65, color="#94A3B8", label="Other case-study genes")
    for yi, total in zip(y, pivot.sum(axis=1)):
        ax_d.text(total + pivot.sum(axis=1).max() * 0.015, yi, f"{int(total):,}", va="center", fontsize=7.5)
    ax_d.set_yticks(y)
    ax_d.set_yticklabels(pivot.index.tolist(), fontsize=8)
    ax_d.set_xlabel("Disease association rows")
    ax_d.set_xlim(0, pivot.sum(axis=1).max() * 1.16)
    _clean(ax_d)
    ax_d.legend(loc="lower right", fontsize=7.5, frameon=False)

    _panel_label(ax_a, "A", x=-0.05, y=1.04)
    _panel_label(ax_b, "B")
    _panel_label(ax_c, "C")
    _panel_label(ax_d, "D")
    _save(fig, "sfig7_main_figure_robustness")


def build_pathway_cutoff_sweep() -> None:
    """sfig8: BH-FDR cutoff sweep + per-source pathway breadth backing Fig 4."""
    from math import comb

    seed = _seed_state_table()
    seed_genes = seed.loc[seed["molecule_type"].str.contains("Gene", case=False, na=False),
                         "canonical_id"].dropna().astype(str).tolist()
    full_parquet = DATA_DIR / "gene_pathways.parquet"
    pathways = pd.read_parquet(full_parquet) if full_parquet.exists() else pd.read_csv(
        TABLE_DIR / "Table_S5_pathway_membership_export.tsv", sep="\t"
    )
    pathways["Pathway_Source"] = pathways["Pathway_Source"].fillna("Unknown")

    universe = set(pathways["Gene_ID"].astype(str))
    seed_set = set(seed_genes)
    seed_in_universe = seed_set & universe
    n = len(seed_in_universe)
    N = len(universe)

    rows: list[dict] = []
    grouped = pathways.groupby(["Pathway_Source", "Pathway_Name"])["Gene_ID"].apply(
        lambda s: set(s.astype(str))
    )
    denom = comb(N, n) if N >= n and n > 0 else 0
    for (src, pname), members in grouped.items():
        K = len(members)
        k = len(members & seed_in_universe)
        if K < 3 or k < 1 or denom == 0:
            continue
        p = 0.0
        for i in range(k, min(K, n) + 1):
            p += comb(K, i) * comb(N - K, n - i) / denom
        rows.append({"source": src, "pathway": pname, "K": K, "k": k, "p": min(max(p, 0.0), 1.0)})

    enriched = pd.DataFrame(rows)
    if not enriched.empty:
        enriched = enriched.sort_values("p").reset_index(drop=True)
        m = len(enriched)
        ranks = np.arange(1, m + 1)
        q_raw = enriched["p"].values * m / ranks
        q = np.minimum.accumulate(q_raw[::-1])[::-1]
        enriched["q"] = q

    fig, axes = plt.subplots(2, 2, figsize=(11.4, 8.0))
    ax_a, ax_b, ax_c, ax_d = axes.ravel()

    # Panel A: BH-FDR cutoff sweep
    cutoffs = [0.01, 0.05, 0.10, 0.20]
    counts = [int((enriched["q"] <= c).sum()) if not enriched.empty else 0 for c in cutoffs]
    ax_a.bar([f"q<={c:g}" for c in cutoffs], counts,
             color=["#0f172a", "#7C3AED", "#94a3b8", "#cbd5e1"])
    ax_a.set_ylabel("Significant pathways")
    _clean(ax_a)

    # Panel B: per-source contribution at q<=0.10
    if not enriched.empty:
        sig = enriched[enriched["q"] <= 0.10]
        per_src = sig["source"].value_counts().sort_values()
        ax_b.barh(per_src.index, per_src.values, color="#7C3AED")
        ax_b.set_xlabel("Significant pathways at q<=0.10")
    _clean(ax_b)

    # Panel C: -log10(q) ranked plot
    if not enriched.empty:
        e_top = enriched.head(40).copy()
        e_top["nlq"] = -np.log10(np.clip(e_top["q"].values, 1e-50, 1.0))
        ax_c.plot(np.arange(len(e_top)), e_top["nlq"].values, marker="o",
                  color="#0f172a", linewidth=1.0, markersize=3.5)
        for thr in (0.05, 0.01):
            ax_c.axhline(-np.log10(thr), linestyle="--", color="#94a3b8", linewidth=1.0)
    ax_c.set_xlabel("Pathway rank")
    ax_c.set_ylabel("-log10(q)")
    _clean(ax_c)

    # Panel D: query coverage k vs pathway size K (top hits)
    if not enriched.empty:
        e_top = enriched.head(120).copy()
        ax_d.scatter(e_top["K"], e_top["k"],
                     c=-np.log10(np.clip(e_top["q"].values, 1e-50, 1.0)),
                     cmap="viridis", s=18, edgecolor="white", linewidth=0.4)
        ax_d.set_xscale("log")
        cbar = plt.colorbar(ax_d.collections[0], ax=ax_d, fraction=0.046, pad=0.03)
        cbar.set_label("-log10(q)", fontsize=8)
    ax_d.set_xlabel("Pathway size K (log)")
    ax_d.set_ylabel("Query overlap k")
    _clean(ax_d)
    for ax, letter in zip((ax_a, ax_b, ax_c, ax_d), ["A", "B", "C", "D"]):
        _panel_label(ax, letter)
    fig.tight_layout()
    _save(fig, "sfig8_pathway_cutoff_sweep")


def build_chat_intent_vs_molecule_search() -> None:
    """sfig9: route split between explicit molecule search and natural language."""
    fig = plt.figure(figsize=(13.0, 8.6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], wspace=0.42, hspace=0.42)
    ax_a = fig.add_subplot(grid[0, 0])
    ax_b = fig.add_subplot(grid[0, 1])
    ax_c = fig.add_subplot(grid[1, 0])
    ax_d = fig.add_subplot(grid[1, 1])

    # Panel A: Heatmap-style presence matrix (route × stage) replacing paired bars
    stages = ["identifier\nparsing", "deterministic\nrouting", "table\nretrieval",
              "optional\nsynthesis", "shared\nstate", "exports"]
    route_matrix = np.array([
        [1, 0, 1, 0, 1, 1],  # molecule search
        [0, 1, 1, 1, 1, 1],  # natural language
    ])
    cmap = matplotlib.colors.ListedColormap(["#f1f5f9", "#2454A6"])
    im = ax_a.imshow(route_matrix, cmap=cmap, aspect="auto", vmin=0, vmax=1)
    ax_a.set_xticks(np.arange(len(stages)))
    ax_a.set_xticklabels(stages, fontsize=7.5)
    ax_a.set_yticks([0, 1])
    ax_a.set_yticklabels(["Molecule\nsearch", "Natural\nlanguage"], fontsize=8.5, fontweight="bold")
    for i in range(2):
        for j in range(len(stages)):
            symbol = "✓" if route_matrix[i, j] else "—"
            color = "white" if route_matrix[i, j] else "#94a3b8"
            ax_a.text(j, i, symbol, ha="center", va="center",
                      fontsize=14, color=color, fontweight="bold")
    # Add grid lines
    for i in range(3):
        ax_a.axhline(i - 0.5, color="white", linewidth=2.0)
    for j in range(len(stages) + 1):
        ax_a.axvline(j - 0.5, color="white", linewidth=2.0)
    ax_a.set_xlabel("Pipeline stage")
    ax_a.tick_params(axis="both", which="both", length=0)

    # Panel B: Caps as stepped/staircase visual on log scale (lollipop with size scaling)
    guard_values = pd.Series(
        {
            "First-pass candidates": 14,
            "Visible seeds": 5,
            "Interactive cap": 25,
            "Target cap": 100,
            "Communication cap": 200,
        }
    )
    cmap_b = plt.cm.plasma
    norm = matplotlib.colors.LogNorm(vmin=1, vmax=guard_values.max())
    y_b = np.arange(len(guard_values))
    for yi, (label, v) in zip(y_b, guard_values.items()):
        c = cmap_b(0.15 + 0.7 * np.log(v) / np.log(guard_values.max()))
        ax_b.hlines(yi, 1, v, color=c, linewidth=3, alpha=0.7)
        ax_b.scatter(v, yi, s=180 + 20 * np.log10(v + 1), color=c,
                     edgecolor="white", linewidth=1.5, zorder=3)
        ax_b.text(v * 1.15, yi, f"{v}", va="center", fontsize=9, fontweight="bold", color=c)
    ax_b.set_yticks(y_b)
    ax_b.set_yticklabels(guard_values.index, fontsize=8)
    ax_b.set_xscale("log")
    ax_b.set_xlim(1, guard_values.max() * 2.5)
    ax_b.set_xlabel("Threshold value (log)")
    ax_b.invert_yaxis()
    _clean(ax_b)

    claim_map = _table("Table_S9_boundaries_claim_support.tsv")
    claim_map = claim_map[claim_map["record_type"] == "claim_to_evidence"].copy()
    module_table_depth: dict[str, int] = {}
    for _, row in claim_map.iterrows():
        claim = str(row.get("claim", "")).lower()
        supp = str(row.get("supporting_supplement", "")).replace(" ", "")
        table_count = supp.lower().count("table")
        if table_count == 0:
            table_count = supp.upper().count("S")
        if "query resolves" in claim:
            module_table_depth["graph"] = max(module_table_depth.get("graph", 0), table_count)
        elif "EV evidence".lower() in claim:
            module_table_depth["EV evidence"] = max(module_table_depth.get("EV evidence", 0), table_count)
        elif "disease evidence".lower() in claim:
            module_table_depth["disease"] = max(module_table_depth.get("disease", 0), table_count)
        elif "Pathway analysis".lower() in claim:
            module_table_depth["pathway"] = max(module_table_depth.get("pathway", 0), table_count)
        elif "Cell context".lower() in claim:
            module_table_depth["cell context"] = max(module_table_depth.get("cell context", 0), table_count)
        elif "LR/PPI".lower() in claim:
            module_table_depth["LR/PPI"] = max(module_table_depth.get("LR/PPI", 0), table_count)

    module_table_depth["assistant"] = 1
    module_table_depth["exports"] = 7

    # Panel C: Module → table support map (radial node diagram with cleaner spacing)
    modules_order = ["graph", "EV evidence", "disease", "pathway", "cell context",
                     "LR/PPI", "assistant", "exports"]
    module_support = {m: module_table_depth.get(m, 1) for m in modules_order}
    ax_c.axis("off")
    ax_c.set_xlim(-1.70, 1.70)
    ax_c.set_ylim(-1.40, 1.40)
    ax_c.set_aspect("equal")
    n = len(modules_order)
    angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n, endpoint=False)
    module_colors = ["#2454A6", "#128A8A", "#B91C1C", "#7C3AED",
                     "#15803D", "#C2410C", "#7C2D12", "#0f172a"]
    # Tables S1..S10 at center as a circle ring (smaller radius)
    table_angles = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    table_pos_xy = {f"S{i+1}": (0.28 * np.cos(a), 0.28 * np.sin(a))
                    for i, a in enumerate(table_angles)}
    for label, (tx, ty) in table_pos_xy.items():
        ax_c.scatter(tx, ty, s=210, color="#334155", edgecolor="white", linewidth=1.0, zorder=3)
        ax_c.text(tx, ty, label, ha="center", va="center", fontsize=6.5,
                  color="white", fontweight="bold", zorder=4)
    module_supporting = {
        "graph": ["S1", "S2"],
        "EV evidence": ["S3"],
        "disease": ["S4"],
        "pathway": ["S5"],
        "cell context": ["S6"],
        "LR/PPI": ["S7"],
        "assistant": ["S8"],
        "exports": ["S1", "S2", "S3", "S4", "S5", "S6", "S7"],
    }
    for i, (m, a) in enumerate(zip(modules_order, angles)):
        mx, my = 0.85 * np.cos(a), 0.85 * np.sin(a)
        for t in module_supporting[m]:
            tx, ty = table_pos_xy[t]
            ax_c.plot([mx, tx], [my, ty], color=module_colors[i], alpha=0.30, linewidth=1.2, zorder=1)
        size = 200 + 70 * len(module_supporting[m])
        ax_c.scatter(mx, my, s=size, color=module_colors[i], edgecolor="white", linewidth=1.6, zorder=4)
        # Label outside the node, with extra clearance, horizontal
        lx, ly = 1.20 * np.cos(a), 1.20 * np.sin(a)
        if lx > 0.05:
            ha = "left"
        elif lx < -0.05:
            ha = "right"
        else:
            ha = "center"
        va = "center"
        n_tables = len(module_supporting[m])
        ax_c.text(lx, ly, f"{m}\n({n_tables} table{'s' if n_tables != 1 else ''})",
                  ha=ha, va=va, fontsize=7.8, fontweight="bold", color=module_colors[i])

    # Panel D: state footprint as nested-circle / waffle hybrid (replace bar)
    state_counts = pd.Series(
        {
            "seeds": 5,
            "inferred\nnodes": 104,
            "edges": 197,
            "EV supported\nnodes": 85,
            "enriched\npathways": 427,
            "disease\nassociations": 2366,
        }
    )
    n = len(state_counts)
    cmap_d = plt.cm.viridis
    log_v = np.log10(state_counts.values + 1)
    norm_v = log_v / log_v.max()
    # Place as concentric scaled bubbles in 2x3 grid
    grid_pos = [(i % 3, i // 3) for i in range(n)]
    ax_d.set_xlim(-0.6, 2.6)
    ax_d.set_ylim(-0.6, 1.6)
    ax_d.axis("off")
    for (gx, gy), (label, v), nv in zip(grid_pos, state_counts.items(), norm_v):
        radius = 0.05 + 0.42 * nv
        circle = plt.Circle((gx, 1 - gy), radius, color=cmap_d(0.2 + 0.7 * nv),
                            ec="white", linewidth=2.0, alpha=0.85)
        ax_d.add_patch(circle)
        ax_d.text(gx, 1 - gy, f"{int(v):,}", ha="center", va="center",
                  color="white", fontsize=10, fontweight="bold")
        ax_d.text(gx, 1 - gy - radius - 0.13, label, ha="center", va="top",
                  fontsize=8, color="#334155", fontweight="bold")
    ax_d.set_aspect("equal")

    _panel_label(ax_a, "A")
    _panel_label(ax_b, "B")
    _panel_label(ax_c, "C", x=-0.02, y=1.02)
    _panel_label(ax_d, "D", x=-0.02, y=1.02)
    _save(fig, "sfig9_natural_language_vs_molecule_search")


def build_validation_sensitivity_summary() -> None:
    """sfig10: null-scale pathway and disease checks plus layer contribution."""
    seed = _seed_state_table()
    seed_genes = seed.loc[seed["molecule_type"].str.contains("Gene", case=False, na=False),
                          "canonical_id"].dropna().astype(str).tolist()
    seed_set = set(seed_genes)

    ev = _table("Table_S3_ev_evidence_export.tsv")
    pathway_export = _table("Table_S5_pathway_membership_export.tsv")
    disease_export = _table("Table_S4_disease_association_export.tsv")
    lr = _cell_lr_layer("ligand_receptor")
    ppi = _table("Table_S7_ppi_bridge_evidence.tsv")

    null = pd.read_csv(HERE / "random_sets.csv").rename(columns={"neurodegenerative_rows": "neurodegenerative_disease_rows"})
    summary = json.loads((HERE / "random_sets_summary.json").read_text())
    case_pathway_rows = summary["pathway_rows"]["case"]
    case_disease_rows = summary["disease_rows"]["case"]
    case_neuro_rows = summary["neurodegenerative_rows"]["case"]

    boundaries = _table("Table_S9_boundaries_claim_support.tsv")
    boundaries = boundaries[boundaries["record_type"] == "interpretation_boundary"].copy()
    roadmap = pd.read_csv(HERE / "original_art" / "roadmap_panel.tsv", sep="\t")

    fig, axes = plt.subplots(2, 3, figsize=(15.6, 9.2))
    plt.subplots_adjust(wspace=0.35, hspace=0.45)
    ax_a, ax_b, ax_c, ax_d, ax_e, ax_f = axes.ravel()

    # Panel A: exported layer footprint.
    layer_counts = pd.Series(
        {
            "EV rows": len(ev),
            "Disease rows": len(disease_export),
            "Pathway rows": len(pathway_export),
            "LR rows": len(lr),
            "Bridge rows": len(ppi),
        }
    )
    ax_a.bar(layer_counts.index, layer_counts.values, color=["#128A8A", "#B91C1C", "#7C3AED", "#C2410C", "#334155"])
    ax_a.set_yscale("log")
    ax_a.set_ylabel("Rows, log scale")
    ax_a.tick_params(axis="x", rotation=25)
    _clean(ax_a)

    # Panel B: pathway row null comparison.
    box = ax_b.boxplot(
        [null["pathway_rows"]],
        positions=[0],
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "#4C1D95", "linewidth": 1.4},
        boxprops={"facecolor": "#ddd6fe", "edgecolor": "#7C3AED"},
        whiskerprops={"color": "#7C3AED"},
        capprops={"color": "#7C3AED"},
    )
    ax_b.scatter([1], [case_pathway_rows], s=70, color="#5B21B6", zorder=3)
    ax_b.set_yscale("log")
    ax_b.set_xticks([0, 1])
    ax_b.set_xticklabels(["Random sets", "Case study"])
    ax_b.set_ylabel("Pathway membership rows, log scale")
    _clean(ax_b)

    # Panel C: disease row null comparison.
    ax_c.boxplot(
        [null["disease_rows"]],
        positions=[0],
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "#7F1D1D", "linewidth": 1.4},
        boxprops={"facecolor": "#fee2e2", "edgecolor": "#B91C1C"},
        whiskerprops={"color": "#B91C1C"},
        capprops={"color": "#B91C1C"},
    )
    ax_c.scatter([1], [case_disease_rows], s=70, color="#991B1B", zorder=3)
    ax_c.set_yscale("log")
    ax_c.set_xticks([0, 1])
    ax_c.set_xticklabels(["Random sets", "Case study"])
    ax_c.set_ylabel("Disease association rows, log scale")
    _clean(ax_c)

    # Panel D: neurodegenerative disease convergence.
    ax_d.boxplot(
        [null["neurodegenerative_disease_rows"]],
        positions=[0],
        widths=0.45,
        patch_artist=True,
        showfliers=False,
        medianprops={"color": "#713F12", "linewidth": 1.4},
        boxprops={"facecolor": "#fef3c7", "edgecolor": "#B45309"},
        whiskerprops={"color": "#B45309"},
        capprops={"color": "#B45309"},
    )
    ax_d.scatter([1], [case_neuro_rows], s=70, color="#92400E", zorder=3)
    ax_d.set_yscale("symlog", linthresh=1)
    ax_d.set_xticks([0, 1])
    ax_d.set_xticklabels(["Random sets", "Case study"])
    ax_d.set_ylabel("Neurodegenerative disease rows, symlog scale")
    _clean(ax_d)

    # Panel E: Boundaries — radar/polar showing reporting depth per module
    boundary_lengths = boundaries.assign(words=boundaries["limitation"].fillna("").str.split().str.len())
    boundary_lengths = boundary_lengths.set_index("module")["words"]
    # Replace ax_e with a polar projection
    ax_e.remove()
    ax_e = fig.add_subplot(2, 3, 5, projection="polar")
    modules_e = list(boundary_lengths.index)
    values_e = boundary_lengths.values.astype(float)
    angles_e = np.linspace(0, 2 * np.pi, len(modules_e), endpoint=False)
    values_closed = np.concatenate([values_e, values_e[:1]])
    angles_closed = np.concatenate([angles_e, angles_e[:1]])
    ax_e.fill(angles_closed, values_closed, color="#B91C1C", alpha=0.20)
    ax_e.plot(angles_closed, values_closed, color="#B91C1C", linewidth=2.0, marker="o",
              markerfacecolor="#B91C1C", markeredgecolor="white", markersize=6)
    ax_e.set_xticks(angles_e)
    ax_e.set_xticklabels([m.replace(" ", "\n", 1) for m in modules_e], fontsize=7)
    ax_e.set_yticklabels([])
    ax_e.set_title("Boundary statement depth (words)", fontsize=8.5, pad=12)
    ax_e.grid(alpha=0.3)

    # Panel F: roadmap cards as submitted (content unchanged)
    ax_f.clear()
    ax_f.imshow(plt.imread(HERE / "original_art" / "s10_panel_f.png"))
    ax_f.axis("off")

    _panel_label(ax, letter)
    _panel_label(ax_e, "E", x=-0.18, y=1.16)
    _panel_label(ax_f, "F", x=-0.32, y=1.05)
    fig.tight_layout()
    _save(fig, "sfig10_validation_sensitivity_summary")


def main() -> None:
    build_section_support_map()
    build_cross_module_case_study_summary()
    build_main_figure_robustness_panels()
    build_validation_sensitivity_summary()


if __name__ == "__main__":
    main()
