"""Figures of Z3 from results/summary.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
P = S["parts"]
plt.rcParams.update({"font.size": 8, "axes.titlesize": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
(HERE / "figures").mkdir(exist_ok=True)
COL = {"C1": "#9e9e9e", "C2": "#3182bd", "C3": "#31a354", "C4": "#d95f02"}
LAB = {"C1": "C1: π = 0", "C2": "C2: π = 0.5, κ = 1", "C3": "C3: π = κ = 1, A = no", "C4": "C4: π = κ = 1, A = yes"}

fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7))

# a. value of the full quadrangle m(M) against eps
ax = axes[0]
eps = [("1", 1.0), ("1/2", 0.5), ("0", 0.0)]
for r in P["A"]:
    ax.plot([x for _, x in eps], [r["mean_m"][k] for k, _ in eps], "-" if r["capacity"] == "full" else "--",
            color=COL[r["setting"]], marker="o", ms=3, lw=1.2)
ax.set_xticks([0, 0.5, 1], ["0", "½", "1"])
ax.set_xlabel("ε, value of a work outside a chapter")
ax.set_ylabel("Mean m(M), value only the four yield")
ax.set_title("a. Process synergy", loc="left")
ax.set_ylim(0, 2.6)

# b. chain of at least 50 years at pi = 1, by transmission and redundancy (full capacity)
ax = axes[1]
B = {(r["transmission"], r["redundancy"], r["pi"], r["capacity"]): r for r in P["B"]}
modes = [("exo0.5", "κ = 0.5"), ("work0", "work,\nκ₀ = 0"), ("work0.5", "work,\nκ₀ = 0.5"), ("exo1", "κ = 1")]
x = range(len(modes))
for off, red, color in ((-0.18, False, "#d95f02"), (0.18, True, "#a63603")):
    full = [B[(m, red, 1.0, "full")]["p_duration_50"] for m, _ in modes]
    z1 = [B[(m, red, 1.0, "z1")]["p_duration_50"] for m, _ in modes]
    ax.bar([i + off for i in x], full, width=0.34, color=color)
    ax.scatter([i + off for i in x], z1, marker="_", s=60, color="black", zorder=3, linewidths=1.2)
ax.set_xticks(list(x), [l for _, l in modes])
ax.set_ylim(0, 1)
ax.set_ylabel("P(golden age lasts ≥ 50 years)")
ax.set_title("b. Continuity, π = 1, A = yes", loc="left")

# c. frontier of the best policy and the heuristics, C4 with preparation
ax = axes[2]
c = next(r for r in P["C"] if r["setting"] == "C4" and r["preparation"])
fr = c["frontier"]
ax.plot([fr[k]["mean_share"] for k in fr], [fr[k]["mean_sigma"] for k in fr], "-o", color="#636363", ms=3, lw=1.2)
for k in ("0.5", "0.99"):
    ax.annotate(f"λ = {k}", (fr[k]["mean_share"], fr[k]["mean_sigma"]), textcoords="offset points", xytext=(4, 3), fontsize=7)
for name, mk in (("preparation", "s"), ("full", "D")):
    h = c["heuristics"][name]
    ax.plot(h["mean_share"], h["mean_sigma"], mk, color="#d95f02", ms=5)
    ax.annotate("full capacity" if name == "full" else "preparation only", (h["mean_share"], h["mean_sigma"]),
                textcoords="offset points", xytext=(-38, -12) if name == "full" else (-62, 7), fontsize=7, color="#d95f02")
ax.axvline(0.5, color="#636363", lw=0.6, ls=":")
ax.set_xlim(0, 0.6)
ax.set_ylim(0, 6)
ax.set_xlabel("Share of Σ carried by transformations")
ax.set_ylabel("Mean Σ (equal weights)")
ax.set_title("c. Best policy, C4 with preparation", loc="left")

handles = [Line2D([], [], color=COL[k], marker="o", ms=3, label=LAB[k]) for k in COL] + [
    Line2D([], [], color="black", ls="-", label="full capacity (a)"), Line2D([], [], color="black", ls="--", label="Z1's policy (a)"),
    Line2D([], [], color="#d95f02", lw=6, label="one F lineage, full capacity (b)"),
    Line2D([], [], color="#a63603", lw=6, label="two F lineages, full capacity (b)"),
    Line2D([], [], color="black", marker="_", ls="none", ms=8, label="Z1's policy (b)")]
fig.legend(handles=handles, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout()
fig.savefig(HERE / "figures" / "z3-validation.png")
plt.close(fig)

# sensitivity
pts = P["D"]
order = sorted(range(len(pts)), key=lambda j: pts[j]["conditions"]["C4|full"]["mean_share"])
fig, ax = plt.subplots(figsize=(7.2, 2.4))
for pos, j in enumerate(order):
    c = pts[j]["conditions"]
    color = "#636363" if not pts[j]["point"].startswith("lhs") else "#bdbdbd"
    ax.plot([pos, pos], [c["C4|z1"]["mean_share"], c["C4|full"]["mean_share"]], color=color, lw=1)
    ax.plot(pos, c["C4|z1"]["mean_share"], "o", mfc="white", mec="#d95f02", ms=4)
    ax.plot(pos, c["C4|full"]["mean_share"], "o", color="#d95f02", ms=4)
ax.axhline(0.5, color="#636363", lw=0.6, ls=":")
ax.set_xticks(range(len(order)), [pts[j]["point"] for j in order], rotation=90, fontsize=6)
ax.set_ylabel("Share of Σ from transformations")
ax.set_ylim(0, 1)
ok = sum(all(p["orderings"].values()) for p in pts)
ax.set_title(f"Sensitivity, C4: Z1's policy (open) and full capacity (filled) at {len(pts)} points; "
             f"orderings O1–O4 hold at {ok} of {len(pts)}", loc="left")
fig.savefig(HERE / "figures" / "z3-sensitivity.png")
plt.close(fig)
print("ok")
