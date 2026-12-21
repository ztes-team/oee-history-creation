"""The two figures of E1 from results/summary.json (matplotlib)."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import oracle  # noqa: E402

S = json.loads((HERE / "results" / "summary.json").read_text(encoding="utf-8"))
EX = S["exact"]
OUT = HERE / "figures"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                     "xtick.labelsize": 8, "ytick.labelsize": 8, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 300, "savefig.bbox": "tight"})
COLORS = {1: "#9e9e9e", 2: "#6baed6", 4: "#3182bd", 8: "#08519c", 24: "#d95f02"}


def p(rho, ks, kc, beta):
    a, b = EX[oracle.cell_key(rho, ks, kc, beta)]["p_goal"]
    return a / b


# Figure 1: P(G*) against overlap, for each capability of Socrates; beta = 0 and beta = 1, kC = 1
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
for ax, beta, title in zip(axes, (0.0, 1.0), ("No trade-off (β = 0)", "Capable agents present shorter (β = 1)")):
    for ks in oracle.KS:
        ax.plot(oracle.RHOS, [p(r, ks, 1, beta) for r in oracle.RHOS], marker="o", ms=3.5, lw=1.4,
                color=COLORS[ks], label=f"k_S = {ks}")
    ax.set_title(title, loc="left")
    ax.set_xlabel("Overlap ρ = ℓ₀/T")
    ax.set_xticks(oracle.RHOS)
    ax.margins(x=0.04, y=0.04)
axes[0].set_ylabel("Exact probability of G*")
axes[1].legend(frameon=False, loc="upper left", title="Socrates checks\norders per tick", title_fontsize=8)
fig.savefig(OUT / "e1-probability.png")
plt.close(fig)

# Figure 2: the gain of the most capable Socrates over the least capable, beta = 0
fig, ax = plt.subplots(figsize=(3.5, 2.6))
for kc, style in ((1, "-"), (5, "--")):
    gain = [p(r, 24, kc, 0.0) - p(r, 1, kc, 0.0) for r in oracle.RHOS]
    ax.plot(oracle.RHOS, gain, style, marker="o", ms=3.5, lw=1.4, color="#08519c", label=f"k_C = {kc}")
ax.set_xlabel("Overlap ρ = ℓ₀/T")
ax.set_ylabel("Gain P(k_S = 24) − P(k_S = 1)")
ax.set_xticks(oracle.RHOS)
ax.set_title("Capability helps only at intermediate overlap (β = 0)", loc="left")
ax.legend(frameon=False, loc="upper left")
ax.margins(x=0.04, y=0.06)
fig.savefig(OUT / "e1-gain.png")
plt.close(fig)
print("figures:", sorted(f.name for f in OUT.glob("*.png")))
