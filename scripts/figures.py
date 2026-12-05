import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = Path("paper/figures")
out.mkdir(exist_ok=True)
a = json.loads(Path("evidence/audit.json").read_text())
s = json.loads(Path("evidence/study.json").read_text())
plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": "#402d52",
    }
)
fig, ax = plt.subplots(figsize=(6.1, 2.8), layout="constrained")
for (g, y), style, c in zip(
    a["split"].items(), ["o-", "s--", "^:"], ["#594189", "#a55b22", "#25645c"]
):
    ax.plot(y, style, color=c, label="γ = " + g, markersize=3)
ax.set(
    xlabel="Model evolution steps since Bull preparation",
    ylabel="Final P(Bull)",
    ylim=(-0.025, 1.04),
    xticks=range(0, 13, 2),
)
ax.legend(ncol=3)
ax.grid(axis="y", alpha=0.25)
fig.savefig(out / "split.png", dpi=185)
plt.close(fig)
fig, ax = plt.subplots(figsize=(6.1, 2.9), layout="constrained")
for i, name in enumerate(
    [
        "iid",
        "markov",
        "order2",
        "hidden",
        "projective",
        "partial",
        "periodic",
        "breaks",
        "ECB",
    ]
):
    u = s[name]["uncertainty"][0]
    v = u["intervals"][0]
    ax.plot([v["lo"], v["hi"]], [i, i], color="#81758c")
    ax.plot(u["mean"], i, "o", color="#594189", ms=4)
ax.axvline(0, color="#a55b22", linestyle="--")
ax.set(
    yticks=range(9),
    yticklabels=[
        "IID",
        "Markov",
        "Order 2",
        "Hidden",
        "Projective",
        "Partial",
        "Periodic",
        "Breaks",
        "ECB FX",
    ],
    xlabel="Instrument minus HMM · mean one-step log loss",
)
fig.savefig(out / "uncertainty.png", dpi=185)
plt.close(fig)
