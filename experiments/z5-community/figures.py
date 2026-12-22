"""Figure of Z5 from results/summary.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
C = {tuple(r["key"]): r for r in S["conditions"]}
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
(HERE / "figures").mkdir(exist_ok=True)
RATES = [(0, "no community", "#bdbdbd"), (10, "community, every 10", "#9ecae1"), (5, "community, every 5", "#3182bd")]
PIS = (0.0, 0.5, 1.0)

fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7))
panels = ((axes[0], lambda r: r["p_duration_50"], "P(golden age lasts ≥ 50 years)", "a. Golden ages of ≥ 50 years", 1.0),
          (axes[1], lambda r: r["m"]["K1"]["en"], "Mean m(M) at ε = 0 (K1)", "b. Value of the quadrangle", 1.8))
for ax, val, ylabel, title, ylim in panels:
    for j, (rate, label, color) in enumerate(RATES):
        xs = [i + (j - 1) * 0.27 for i in range(len(PIS))]
        ax.bar(xs, [val(C[(pi, rate, "none", "full")]) for pi in PIS], width=0.25, color=color)
        ax.scatter(xs, [val(C[(pi, rate, "none", "z1")]) for pi in PIS], marker="_", s=50, color="black", zorder=3, linewidths=1.1)
        ax.scatter(xs, [val(C[(pi, rate, "need-first", "full")]) for pi in PIS], marker="o", s=12, facecolor="white",
                   edgecolor="#d95f02", zorder=4, linewidths=1.0)
    ax.set_xticks(range(len(PIS)), [f"π₀ = {p:g}" for p in PIS])
    ax.set_ylim(0, ylim)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left")

ax = axes[2]
rows = [(f"{pi}|{rate}|none", f"π₀={pi:g}, {lab}") for pi in (0.0, 0.5, 1.0) for rate, lab in ((0, "none"), (10, "c=10"), (5, "c=5"))]
marks = {"K1": ("o", "#636363"), "K2": ("s", "#31a354"), "K3": ("^", "#756bb1")}
for y, (k, label) in enumerate(rows):
    for rule, (mk, color) in marks.items():
        v = S["thresholds"][k][rule]
        if isinstance(v, float):
            ax.plot(v, y, mk, color=color, ms=4)
        else:
            ax.text(1.02 if v == "always" else -0.02, y, v, ha="left" if v == "always" else "right", va="center",
                    fontsize=6, color=color)
ax.set_yticks(range(len(rows)), [l for _, l in rows], fontsize=7)
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xlabel("ε* (capacity helps the quadrangle below it)")
ax.set_title("c. Threshold, no teaching by Aspasia", loc="left")

handles = [Patch(color=c, label=l + " (full capacity)") for _, l, c in RATES] + [
    Line2D([], [], color="black", marker="_", ls="none", ms=8, label="Z1's policy"),
    Line2D([], [], color="#d95f02", marker="o", mfc="white", ls="none", ms=4, label="with Aspasia's need-first teaching"),
    Line2D([], [], color="#636363", marker="o", ls="none", ms=4, label="K1: one of each"),
    Line2D([], [], color="#31a354", marker="s", ls="none", ms=4, label="K2: broad"),
    Line2D([], [], color="#756bb1", marker="^", ls="none", ms=4, label="K3: narrow")]
fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout()
fig.savefig(HERE / "figures" / "z5-community.png")
plt.close(fig)
print("ok")
