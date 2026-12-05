"""Show each prespecified synthetic realization, including losses for the instrument."""

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

rows = json.loads(Path("evidence/v02/recovery.json").read_text())
groups = list(dict.fromkeys(r["generator"] for r in rows))
fig, axes = plt.subplots(1, 2, figsize=(8.1, 4.5), sharex=True, sharey=True)
for ax, n in zip(axes, [400, 1200]):
    ax.axvline(0, color="#736b77", lw=1)
    for i, name in enumerate(groups):
        points = [r for r in rows if r["generator"] == name and r["n"] == n]
        for j, r in enumerate(points):
            ax.scatter(
                r["delta"], i + (j - 2.5) * 0.067, s=15, color="#563d72", alpha=0.88
            )
    ax.set_title(f"{n:,} symbols", fontsize=12)
    ax.set_xlabel("Instrument − HMM (nats / target)")
    ax.grid(axis="y", color="#ddd8df", lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    ax.xaxis.set_major_locator(MaxNLocator(5))
axes[0].set_yticks(
    range(len(groups)),
    [
        "Fair IID",
        "First-order Markov",
        "Persistent HMM",
        "Fast HMM",
        "Strength 0",
        "Strength 0.35",
        "Strength 0.70",
        "Projective",
        "Alternating",
    ],
)
axes[0].invert_yaxis()
fig.tight_layout()
fig.savefig("paper/figures/seed-differences.png", dpi=195, bbox_inches="tight")
