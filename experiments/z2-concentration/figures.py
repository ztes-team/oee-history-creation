"""Figures of Z2 from results/summary.json: shares and synergy by foresight and preparation, and the
timelines of one seed under Z1's policy and under full capacity."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle  # noqa: E402

S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
F = S["frequencies"]
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
(HERE / "figures").mkdir(exist_ok=True)
H = oracle.FORESIGHT

# ---- 1. shares and synergy ----
GROUPS = [((0.0, 0.5, True), "no succession (π = 0)", "#9e9e9e"),
          ((0.5, 1.0, True), "π = 0.5, κ = 1, A = yes", "#3182bd"),
          ((1.0, 1.0, False), "π = κ = 1, A = no", "#31a354"),
          ((1.0, 1.0, True), "π = κ = 1, A = yes", "#d95f02")]
fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6))
for ax, name, title in ((axes[0], "equal", "Equal weights"), (axes[1], "super", "Superadditive weights")):
    for base, label, color in GROUPS:
        for prep, style in ((False, "--"), (True, "-")):
            y = [F[oracle.condition_key(*base, h, prep)]["mean_share_transformation"][name] for h in H]
            ax.plot(H, y, style, color=color, marker="o", ms=3, lw=1.2)
    ax.axhline(0.5, color="#636363", lw=0.6, ls=":")
    ax.set_xticks(H)
    ax.set_ylim(0, 0.85)
    ax.set_xlabel("Foresight h (ticks)")
    ax.set_title(title, loc="left")
axes[0].set_ylabel("Share of Σ carried by transformations")
ax = axes[2]
base = (1.0, 1.0, True)
for name, color in (("equal", "#636363"), ("super", "#d95f02")):
    for prep, style in ((False, "--"), (True, "-")):
        y = [F[oracle.condition_key(*base, h, prep)]["mean_sigma"][name] for h in H]
        ax.plot(H, y, style, color=color, marker="o", ms=3, lw=1.2)
ax.set_xticks(H)
ax.set_ylim(0, 4.5)
ax.set_xlabel("Foresight h (ticks)")
ax.set_ylabel("Mean Σ per run")
ax.set_title("Price of foresight, π = κ = 1, A = yes", loc="left")
ax.text(4.1, F[oracle.condition_key(*base, 4, True)]["mean_sigma"]["super"], "superadditive", color="#d95f02", va="center", fontsize=7)
ax.text(4.1, F[oracle.condition_key(*base, 4, True)]["mean_sigma"]["equal"], "equal", color="#636363", va="center", fontsize=7)
handles = [Line2D([], [], color=c, marker="o", ms=3, label=l) for _, l, c in GROUPS] + [
    Line2D([], [], color="black", ls="-", label="with preparation"),
    Line2D([], [], color="black", ls="--", label="without preparation")]
fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
fig.tight_layout()
fig.savefig(HERE / "figures" / "z2-shares.png")
plt.close(fig)

# ---- 2. timelines of one seed ----
COLOR = {"transformation": "#d95f02", "logos": "#3182bd", "legitimacy": "#31a354", "transfer": "#756bb1"}
NAMES = {"T": "creator (Aspasia)", "P": "political authority", "F": "philosophical authority", "I": "instrument"}
fig, axes = plt.subplots(2, 1, figsize=(7.2, 4.6), sharex=True)
for ax, label, title in zip(axes, ("z1-policy", "capacity"), ("Z1's policy (h = 0, no preparation)",
                                                              "Full capacity (h = 4, preparation)")):
    t = S["traces"][label]
    cell = next(c for c in S["conditions"] if c["condition"] == t["condition"])
    cond = (cell["pi"], cell["kappa"], cell["A"], cell["h"], cell["preparation"])
    holders, r = oracle.run(cond, t["seed"])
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
        if w["kind"] == "transformation" and w["status"] == "completed":
            ax.text((w["start"] + w["end"]) / 2, 4.1, str(w["length"]), ha="center", va="center", color="white", fontsize=6.5, zorder=3)
    ax.set_yticks(range(5), [NAMES[x] for x in oracle.ROLES[::-1]] + ["works"])
    ax.set_title(f"{title}: π = κ = 1, A = yes, seed {t['seed']}; {r['counts']['transformation']} transformations, "
                 f"Σ equal {r['sigma_equal']:.2f}, superadditive {r['sigma_super']:.2f}, waiting {r['waiting']} ticks", loc="left")
    ax.set_xlim(-1, oracle.T)
axes[1].set_xlabel("Tick (year); the number in a transformation is its length")
handles = [Patch(color=COLOR[k], label=k) for k in COLOR] + [
    Patch(facecolor="white", edgecolor="#d95f02", label="abandoned (outline)"),
    Patch(facecolor="white", edgecolor="#636363", hatch="////", label="holder without competence"),
    Patch(color="#f0f0f0", label="co-presence of all four"), Patch(color="#fdd0a2", label="window (golden age)")]
fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.0))
fig.savefig(HERE / "figures" / "z2-timelines.png")
plt.close(fig)
print("ok")
