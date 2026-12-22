"""Figure of Z4 from results/summary.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
C = {(r["part"], tuple(r["key"])): r for r in S["conditions"]}
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
(HERE / "figures").mkdir(exist_ok=True)
POL = [("none", "none", "#bdbdbd"), ("need", "need", "#9ecae1"), ("reserve", "reserve", "#3182bd"), ("need-first", "need-first*", "#d95f02")]
PIS = (0.0, 0.5, 1.0)

fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7))
for ax, key, ylabel, title, ylim in ((axes[0], "p_duration_50", "P(golden age lasts ≥ 50 years)", "a. Succession through teaching", 1.0),
                                     (axes[1], "m0", "Mean m(M) at ε = 0 (K1)", "b. Value of the quadrangle", 1.8)):
    for j, (pol, label, color) in enumerate(POL):
        xs = [i + (j - 1.5) * 0.2 for i in range(len(PIS))]
        val = lambda r: r[key] if key != "m0" else r["m"]["K1"]["en"]
        ax.bar(xs, [val(C[("A", (pi, pol, "full"))]) for pi in PIS], width=0.19, color=color)
        ax.scatter(xs, [val(C[("A", (pi, pol, "z1"))]) for pi in PIS], marker="_", s=40, color="black", zorder=3, linewidths=1.1)
    ax.set_xticks(range(len(PIS)), [f"π₀ = {p:g}" for p in PIS])
    ax.set_ylim(0, ylim)
    ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left")

ax = axes[2]
rows = [("B|C1", "C1"), ("B|C2", "C2"), ("B|C4", "C4"), ("A|0.0|need-first", "π₀=0, need-first*"),
        ("A|0.5|need-first", "π₀=0.5, need-first*"), ("A|0.5|reserve", "π₀=0.5, reserve"), ("A|1.0|none", "π₀=1, none")]
marks = {"K1": ("o", "#636363"), "K2": ("s", "#31a354"), "K3": ("^", "#756bb1")}
for y, (k, label) in enumerate(rows):
    for rule, (mk, color) in marks.items():
        v = S["thresholds"][k][rule]
        if isinstance(v, float):
            ax.plot(v, y, mk, color=color, ms=4.5)
        else:
            ax.text(1.02 if v == "always" else -0.02, y, v, ha="left" if v == "always" else "right", va="center", fontsize=6.5, color=color)
ax.set_yticks(range(len(rows)), [l for _, l in rows])
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xlabel("ε* (capacity helps the quadrangle below it)")
ax.set_title("c. Threshold by content of the chapter", loc="left")

handles = [Patch(color=c, label=l + " (full capacity)") for _, l, c in POL] + [
    Line2D([], [], color="black", marker="_", ls="none", ms=8, label="Z1's policy"),
    Line2D([], [], color="#636363", marker="o", ls="none", ms=4, label="K1: one of each"),
    Line2D([], [], color="#31a354", marker="s", ls="none", ms=4, label="K2: broad"),
    Line2D([], [], color="#756bb1", marker="^", ls="none", ms=4, label="K3: narrow")]
fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout()
fig.savefig(HERE / "figures" / "z4-succession-valuation.png")
plt.close(fig)
print("ok")
