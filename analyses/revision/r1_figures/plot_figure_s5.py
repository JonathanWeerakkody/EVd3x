"""Figure S5: panels A-C from the submitted art, panel D redrawn from summary_figures_1_3_5.json."""
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
here = Path(__file__).resolve().parent
figures = here.parents[1] / "figures"
mpl.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica"]})
k = 600 / 130
box = tuple(int(v * k) for v in (128, 125, 985, 690))
page = Image.open(here / "original_art" / "s5page.png").convert("RGB").crop(box)
ImageDraw.Draw(page).rectangle([int((540 - 128) * k), int((428 - 125) * k), page.width, page.height], fill="white")

s = json.loads((here / "summary_figures_1_3_5.json").read_text())["figure1"]
significant = int(pd.read_csv(here / "pathway_enrichment_26genes.csv").significant.sum())
rows = len(pd.read_csv(here.parent / "supplementary_table_sources" / "Table_S4_disease_association_export.tsv", sep="\t"))
items = [(s["seeds"], "seeds", "#4E7E9E"), (s["nodes"] - s["seeds"], "inferred\nnodes", "#45B58E"),
         (s["edges"], "edges", "#57C48A"), (s["ev"], "EV supported\nnodes", "#45B58E"),
         (significant, "significant\npathways (26 genes)", "#74D07A"), (rows, "disease\nassociation rows", "#C6E247")]

width = 7.0
height = width * page.height / page.width
fig = plt.figure(figsize=(width, height))
ax = fig.add_axes([0, 0, 1, 1])
ax.imshow(np.asarray(page), interpolation="lanczos")
ax.axis("off")
x0, y0 = (550 - 128) * k, (428 - 125) * k
w, h = page.width - x0, page.height - y0
ax.text(x0 + w * .01, y0 + h * .08, "D", fontsize=9, fontweight="bold", va="center")
for i, (value, name, color) in enumerate(items):
    cx = x0 + w * (.22 + .31 * (i % 3))
    cy = y0 + h * (.20 if i < 3 else .65)
    ax.scatter(cx, cy, s=150 + 120 * np.log10(value), color=color, zorder=3)
    ax.text(cx, cy, f"{value:,}", fontsize=6.5, fontweight="bold", color="white", ha="center", va="center", zorder=4)
    ax.text(cx, cy + h * .18, name, fontsize=5.5, fontweight="bold", color="#334155", ha="center", va="center")
ax.set_xlim(0, page.width)
ax.set_ylim(page.height, 0)
fig.savefig(figures / "Figure_S5_recalculated.png", dpi=page.width / width, facecolor="white")
print("wrote Figure_S5_recalculated")
