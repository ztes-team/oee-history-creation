"""Timelines of two representative Z1 runs (a migration and an open halt), from results/summary.json."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle  # noqa: E402

S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
COLOR = {"transformation": "#d95f02", "logos": "#3182bd", "legitimacy": "#31a354", "transfer": "#756bb1"}
NAMES = {"T": "creator (Aspasia)", "P": "political authority", "F": "philosophical authority", "I": "instrument"}

fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
for ax, outcome in zip(axes, ("migration", "open")):
    t = S["traces"][outcome]
    cond = next(c for c in S["conditions"] if c["condition"] == t["condition"])
    run = cond["runs"][t["seed"]]
    holders = {k: [tuple(h) for h in v] for k, v in run["holders"].items()}
    _, r = oracle.run((cond["pi"], cond["kappa"], cond["A"]), t["seed"])
    for a, b in r["co_presence"]:
        ax.axvspan(a - 0.5, b + 0.5, color="#f0f0f0", zorder=0)
    for a, b in r["windows"]:
        ax.axvspan(a - 0.5, b + 0.5, color="#fdd0a2", zorder=0.5)
    for y, role in enumerate(oracle.ROLES[::-1]):
        for s, l, comp in holders[role]:
            ax.barh(y, min(l, oracle.T - s), left=s - 0.5, height=0.5, color="#636363" if comp else "white",
                    edgecolor="#636363", hatch=None if comp else "////", zorder=2)
    for w in r["works"]:
        ax.barh(4.1, w["end"] - w["start"] + 1, left=w["start"] - 0.5, height=0.55,
                color=COLOR[w["kind"]] if w["status"] == "completed" else "white", edgecolor=COLOR[w["kind"]], zorder=2)
    ax.set_yticks(range(5), [NAMES[x] for x in oracle.ROLES[::-1]] + ["works"])
    fw = r["first_window"]
    ax.set_title(f"{outcome.capitalize()}: {t['condition'].replace('|', ', ')}, seed {t['seed']}; "
                 f"first window {fw['founding']}–{fw['end']}, class {fw['class']}", loc="left")
    ax.set_xlim(-1, oracle.T)
axes[1].set_xlabel("Tick (year)")
handles = [Patch(color=COLOR[k], label=k) for k in COLOR] + [
    Patch(facecolor="white", edgecolor="#d95f02", label="abandoned (outline)"),
    Patch(facecolor="white", edgecolor="#636363", hatch="////", label="holder without competence"),
    Patch(color="#f0f0f0", label="co-presence of all four"), Patch(color="#fdd0a2", label="window (golden age)")]
fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.0))
(HERE / "figures").mkdir(exist_ok=True)
fig.savefig(HERE / "figures" / "z1-timelines.png")
print("ok")
