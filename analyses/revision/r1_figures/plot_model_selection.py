"""Figure S11: an untuned small local model keeps the EVd3x assistant interactive on a CPU-only server.

Server: Hetzner CPX42 (8 shared AMD EPYC vCPUs, 16 GB RAM, no GPU).
Inputs (source_data/):
  local_model_benchmark_screen.csv  run 1, six candidates, 2,048-token context, 4 threads (latency screen; analyst requests)
  local_model_benchmark.csv         run 2, 4,096-token context, router output limit 512 tokens (accuracy; models completed)
  live_chat_latency.csv             production chat after deployment (5 repeats per question)
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

here = Path(__file__).resolve().parent
exec(open(Path.home() / ".claude/skills/figure-style/kernel.py").read())
apply_figure_style(sizes=(8, 7, 6))

BUDGET_S = 5.0
LABEL = {"qwen2.5:1.5b": "Qwen2.5 1.5B", "gemma3:1b": "Gemma 3 1B", "qwen3.5:0.8b": "Qwen3.5 0.8B",
         "qwen3.5:2b": "Qwen3.5 2B", "qwen3.5:4b": "Qwen3.5 4B", "gemma4:e2b": "Gemma 4 E2B"}
DEPLOYED = "qwen2.5:1.5b"      # routing model
ANSWER = "gemma4:e2b"          # streamed answer model
ANS_COLOR = "#2e8b57"
FOCAL, OTHER, WARN = "#1f5fa8", "#9aa4ad", "#d08a1e"


def load(name):
    df = pd.read_csv(here / name)
    for c in ("pass", "valid_json"):
        if c in df:
            df[c] = df[c].astype(str) == "True"
    return df


screen, acc, live = load("local_model_benchmark_screen.csv"), load("local_model_benchmark.csv"), load("live_chat_latency.csv")
g4 = load("local_model_benchmark_gemma4_production.csv")
acc = pd.concat([acc, g4[g4.model == "gemma4:e2b"]], ignore_index=True)

lat = []
for model, g in screen[screen.task == "analyst"].groupby("model", sort=False):
    t = g[g.seconds > 0].seconds
    if model in LABEL and len(t) >= len(g) - 1:
        lat.append({"model": model, "median_s": t.median(), "n": len(t)})
lat = pd.DataFrame(lat).sort_values("median_s")
summ = []
for model, g in acc.groupby("model", sort=False):
    r, a = g[g.task == "router"], g[g.task == "analyst"]
    summ.append({"model": model, "routing_correct": int(r["pass"].sum()), "routing_n": len(r),
                 "grounded_correct": int(a["pass"].sum()), "grounded_n": len(a),
                 "median_s": g.seconds.median()})
summ = pd.DataFrame(summ)
lat.to_csv(here / "local_model_latency_screen.csv", index=False)
summ.to_csv(here / "local_model_benchmark_summary.csv", index=False)

fig = plt.figure(figsize=(7.2, 5.3))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.7, wspace=0.6)
axA, axB, axC = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

# A
y = np.arange(len(lat))
cols = [FOCAL if m == DEPLOYED else ANS_COLOR if m == ANSWER else (OTHER if s <= BUDGET_S else WARN) for m, s in zip(lat.model, lat.median_s)]
axA.hlines(y, 0, lat.median_s, color=cols, lw=1.2)
axA.scatter(lat.median_s, y, color=cols, s=24, zorder=3)
for yi, (_, r) in zip(y, lat.iterrows()):
    axA.text(r.median_s + 0.25, yi, f"{r.median_s:.1f} s" + (f" (n = {r.n})" if r.n != lat.n.max() else ""), va="center", fontsize=6)
axA.axvline(BUDGET_S, color="#555", lw=0.8, ls="--")
axA.text(BUDGET_S + 0.12, 3.5, "5 s budget", fontsize=6, color="#555", va="center")
axA.set_yticks(y, [LABEL[m] for m in lat.model])
axA.invert_yaxis()
axA.set_xlim(0, lat.median_s.max() * 1.22)
axA.set_xlabel(f"Median time per grounded-answer request (s; 8 shared vCPUs, 4 threads, 2,048-token context; n = {int(lat.n.max())} per model)")
axA.set_title("Qwen3.5 2B and 4B exceed the 5 s interactive budget", loc="left")

# B
order = [m for m in [DEPLOYED, ANSWER, "gemma3:1b"] if m in set(summ.model)]
S = summ.set_index("model").loc[order]
x = np.arange(2)
w = 0.26
for i, m in enumerate(order):
    vals = [S.loc[m, "routing_correct"] / S.loc[m, "routing_n"] * 100, S.loc[m, "grounded_correct"] / S.loc[m, "grounded_n"] * 100]
    color = FOCAL if m == DEPLOYED else ANS_COLOR if m == ANSWER else OTHER
    bars = axB.bar(x + (i - 1) * w, vals, w, color=color, label=LABEL[m])
    for b, num, den in zip(bars, [S.loc[m, "routing_correct"], S.loc[m, "grounded_correct"]], [S.loc[m, "routing_n"], S.loc[m, "grounded_n"]]):
        axB.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{num}/{den}", ha="center", fontsize=5.5)
axB.set_xticks(x, ["Opening the\nright view", "Grounded\nanswers"])
axB.set_ylim(0, 125)
axB.set_ylabel("Cases passing checks (%)")
axB.set_title("Accuracy at a 4,096-token context", loc="left")
axB.legend(frameon=False, fontsize=6, loc="upper left", ncol=1, bbox_to_anchor=(0.0, 1.06))

# C
kinds = list(dict.fromkeys(live.question_type))
short = {"Specific question, answered from records": "Specific\nquestion\n(records)",
         "Open question, streamed local model": "Open\nquestion\n(Gemma 4)",
         "Command that loads a view": "Command\nloading\na view"}
rng = np.random.default_rng(0)
for i, k in enumerate(kinds):
    g = live[live.question_type == k]
    streamed = (g.total_s - g.first_word_s).median() > 0.2
    if streamed:
        axC.scatter(rng.normal(i - 0.13, 0.035, len(g)), g.first_word_s, s=9, color=ANS_COLOR, alpha=0.75, lw=0)
        axC.text(i - 0.25, g.first_word_s.median() + 0.45, f"first word\n{g.first_word_s.median():.1f} s", ha="center", va="bottom", fontsize=5.5, color=ANS_COLOR)
        axC.scatter(rng.normal(i + 0.13, 0.035, len(g)), g.total_s, s=9, color=FOCAL, alpha=0.55, lw=0)
        axC.text(i + 0.13, g.total_s.max() + 0.25, f"full answer {g.total_s.median():.1f} s", ha="center", va="bottom", fontsize=5.5)
    else:
        axC.scatter(rng.normal(i, 0.05, len(g)), g.total_s, s=9, color=FOCAL, alpha=0.55, lw=0)
        axC.text(i, g.total_s.max() + 0.25, f"{g.total_s.median():.1f} s", ha="center", va="bottom", fontsize=5.5)
axC.set_xticks(range(len(kinds)), [short.get(k, k) for k in kinds])
axC.set_ylim(0, live.total_s.max() + 1.2)
axC.axhline(BUDGET_S, color="#555", lw=0.8, ls="--")
axC.set_ylabel("Live response time (s)")
axC.set_title("Deployed chat: text appears in under 1 s", loc="left")
axC.margins(x=0.15)

for ax, letter in zip([axA, axB, axC], "ABC"):
    panel_letter(ax, letter, case="upper")
out = here.parent / "figures" / "Figure_S11_local_model_selection"
fig.savefig(f"{out}.png", dpi=300, bbox_inches="tight")
fig.savefig(f"{out}.pdf", bbox_inches="tight")
print(lat.round(2).to_string()); print(summ.to_string())
print(live.groupby("question_type")[["first_word_s","total_s"]].median().round(2))
