"""Draw main Figure 7 from the attributed capability matrix and retrieval audit."""
from pathlib import Path
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd

skill_dir = Path.home() / ".codex" / "skills" / "figure-style"
sys.path.insert(0, str(skill_dir))
from kernel import apply_figure_style

apply_figure_style()
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "pdf.fonttype": 42,
    "svg.fonttype": "none",
    "font.size": 7.5,
})

root = Path(__file__).resolve().parent
out = root.parent / "figures" / "Figure_7_comparison"
matrix = pd.read_csv(root / "comparator_capabilities.csv")
baselines = pd.read_csv(root / "provider_retrieval_summary.csv")
fig = plt.figure(figsize=(183/25.4, 165/25.4), facecolor="white")
a = fig.add_axes([0.04, 0.402, 0.93, 0.558])
a.set(xlim=(0,100), ylim=(12.35,-1.06))
a.axis("off")
a.text(0,-0.87,"A",fontsize=11,fontweight="bold")
a.text(4,-0.85,"Documented capabilities across EV and general-purpose resources",fontsize=9.5,fontweight="semibold")
names = ["Cargo\nrecords", "Study\nmethods", "Gene-set\ncontext", "Interaction\ncontext", "AI-assisted\nanalysis"]
fields = ["cargo_trace", "study_methods", "gene_set_context", "interaction_context","general_ai_analysis"]
x_positions = [45,57,69,81,93]
a.text(2,0.7,"Resource",fontweight="bold",color="#203245")
a.text(19.5,0.7,"Documented focus",fontweight="bold",color="#203245")
for x,name in zip(x_positions,names):
    a.text(x,.55,name,ha="center",va="center",fontweight="bold",color="#203245")
for r,row in matrix.iterrows():
    y=r+1.84
    shade = "#E0EEF1" if r == 0 else ("#F1F4F6" if r%2 == 0 else "white")
    a.axhspan(y-.46,y+.46,facecolor=shade,zorder=0)
    a.text(2,y,row.resource,ha="left",va="center",fontweight="bold" if r==0 else "normal")
    a.text(19.5,y,row.documented_focus,ha="left",va="center",fontsize=7.0)
    for x,field in zip(x_positions,fields):
        value = row[field]
        color = "#126A74" if value=="Native" else "#465C70" if value!="—" else "#8392A0"
        a.text(x,y,value,ha="center",va="center",color=color,fontsize=7)
fig.text(.04,.365,"Capability entries describe documented functions. Via sources or tools denotes a connector, search or analysis workflow.",fontsize=7.2,color="#394B5C")

fig.text(.04,.320,"B",fontsize=11,fontweight="bold")
fig.text(.077,.320,"Prior evidence coverage for two external plasma EV input lists",fontsize=9.5,fontweight="semibold")
providers = ["EVd3x combined", "Vesiclepedia", "ExoCarta", "SVAtlas"]
labels = ["Plasma EV proteins (n = 10)", "CRC-study markers (n = 3)"]
for idx, ((_, subset), heading) in enumerate(zip(baselines.groupby("panel",sort=False),labels)):
    ax=fig.add_axes([.225+idx*.397,.104,.324,.165])
    ax.set_title(heading,fontsize=8,loc="left",pad=4,fontweight="bold")
    ax.spines[["right","top","left"]].set_visible(False)
    ax.tick_params(axis="y",length=0,pad=6)
    ax.set_axisbelow(True)
    ax.grid(axis="x",color="#DCE4E9",linewidth=.6)
    for y, (_, row) in enumerate(subset.iterrows()):
        ax.barh(y,row.inputs,color="#E8EDF0",height=.47)
        ax.barh(y,row.any_covered,color="#A1C3CD",height=.47)
        ax.barh(y,row.plasma_covered,color="#126A74",height=.47)
        ax.text(row.inputs+.12,y,f"{row.plasma_covered} / {row.any_covered}",va="center",fontsize=7)
    ax.set_yticks(range(len(providers)),providers if idx==0 else [""]*len(providers))
    ax.invert_yaxis()
    n=int(subset.inputs.iloc[0])
    ax.set_xticks([0,2,4,6,8,10] if n==10 else [0,1,2,3])
    ax.set_xlim(0,n*1.25)
fig.text(.5,.057,"Molecules with ≥1 prior PubMed-linked record",ha="center",fontsize=7.5)
fig.text(.04,.023,"Dark: plasma label. Light: other sample labels. Numbers show plasma / any. Index studies excluded. Provider rows use the same snapshot.",fontsize=7.0,color="#394B5C")
for extension in ("pdf","svg","png"):
    fig.savefig(out.with_suffix(f".{extension}"),dpi=300)
