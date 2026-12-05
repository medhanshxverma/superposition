"""Build v0.3 tables and the numerical witness from verified release evidence."""

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

root = Path("evidence/v03")
paper = Path("paper")


def read(path):
    return json.loads((root / path).read_text())


def table(name, head, rows):
    lines = [
        r"\begin{tabular}{l" + "r" * (len(head) - 1) + "}",
        r"\toprule",
        " & ".join(head) + r"\\",
        r"\midrule",
    ]
    lines.extend(" & ".join(map(str, row)) + r"\\" for row in rows)
    (paper / ("v03-" + name + ".tex")).write_text(
        "\n".join(lines + [r"\bottomrule", r"\end{tabular}"]) + "\n"
    )


def prose(name, value):
    (paper / ("v03-" + name + "-text.tex")).write_text(value + "\n")


def sci(x):
    if x == 0:
        return "0"
    a, b = f"{x:.2e}".split("e")
    return "$" + a + r"\times10^{" + str(int(b)) + "}$"


s = read("summary.json")
m = read("macos/review.json")
l = read("linux/review.json")
h = read("macos/historical.json")
hl = read("linux/historical.json")
f = s["fixed"]
c = s["shared_maps"]
table(
    "platform",
    ["Maximum absolute discrepancy", "macOS versus Linux"],
    [
        ["Corrected mean objective, identical vectors", sci(f["stable"])],
        ["Corrected gradient component, identical vectors", sci(f["analytic"])],
        ["Legacy forward difference, identical vectors", sci(f["legacy_fd"])],
        ["Legacy objective, identical rounded maps", sci(c["frozen"])],
        ["Forward difference, identical rounded maps", sci(c["frozen_fd"])],
        [
            "Locally constructed map entry at four starts",
            sci(c["max_map_entry_change"]),
        ],
        ["Final one-step probability, identical vectors", sci(f["last_p"])],
    ],
)


def winner(r, method):
    return r["gbp"]["runs"][r["gbp"]["selected"][method]]


mi, li = [winner(r, "FD identical start")["start_id"] + 1 for r in [m, l]]
prose(
    "platform",
    f"The archived finite-difference procedure reproduced the original first macOS start and fourth Linux start, including the held-out losses. Regenerating the same seeded uniform starts differed by up to {sci(max(x['initial_gap'] for x in s['traces']['Archived FD']))} in the coordinates. With literal initial vectors, the finite-difference procedure selected start {mi} on macOS and {li} on Linux. On the common fixed vectors the largest Python-versus-Numba legacy objective gap was {sci(f['max_python_jit_gap'])}. These controls distinguish variation in input construction, rounding and the numerical score. They do not identify a particular compiler instruction or establish that Accelerate warnings caused the GBP result.",
)
methods = [
    "Archived FD",
    "FD identical start",
    "L-BFGS-B 15 iterations",
    "Stable L-BFGS-B",
    "Stable SLSQP",
    "Logit coordinates",
]
table(
    "methods",
    ["GBP procedure", "Starts M/L", "Eval. M/L", "Val. M", "Test M", "Test L"],
    [
        [
            k,
            f"{a['start_id']+1}/{b['start_id']+1}",
            f"{a['evaluations']}/{b['evaluations']}",
            f"{a['validation']:.7f}",
            f"{a['test']:.7f}",
            f"{b['test']:.7f}",
        ]
        for k in methods
        for a, b in [(winner(m, k), winner(l, k))]
    ],
)
table(
    "history",
    ["Model", "Treasury NLL", "BTC NLL", "Treasury Brier", "BTC Brier"],
    [
        [
            k,
            *[
                f"{h[asset]['scores'][k][metric]:.6f}"
                for metric in ["logloss", "brier"]
                for asset in ["Treasury10", "BTC"]
            ],
        ]
        for k in h["BTC"]["scores"]
    ],
)
paras = []
for name, r in h.items():
    adj = r["intervals"][1]["adjusted"]
    rr = hl[name]
    adj2 = rr["intervals"][1]["adjusted"]
    paras.append(
        f"{name} had {r['test_origins']} matched targets. Validation selected {r['classical']}. On macOS the instrument-minus-comparator difference was {r['delta']:+.6f} nats per target, with adjusted interval [{adj[0]:+.6f}, {adj[1]:+.6f}]. Linux selected {rr['classical']} and gave {rr['delta']:+.6f} [{adj2[0]:+.6f}, {adj2[1]:+.6f}]."
    )
prose(
    "history",
    " ".join(paras)
    + " The fair coin beat the instrument on BTC; order-three Markov scored better than the instrument on Treasury. Neither test ranking was used to choose the primary comparator.",
)
rows = []
for name in dict.fromkeys(r["generator"] for r in s["synthetic"]):
    rs = [r for r in s["synthetic"] if r["generator"] == name]
    rows.append(
        [
            name,
            *[r["wins"] for r in rs],
            f"{rs[-1]['delta']:+.5f}",
            f"{rs[-1]['oracle_instrument']:.4f}",
            f"{rs[-1]['oracle_classical']:.4f}",
        ]
    )
table(
    "synthetic",
    [
        "Generator",
        "Wins 300",
        "900",
        "1800",
        r"$\Delta$ 1800",
        "MAE inst.",
        "MAE class.",
    ],
    rows,
)
strong = next(
    r for r in s["synthetic"] if r["generator"] == "strong" and r["n"] == 1800
)
prose(
    "synthetic",
    f"Wins count lower test log loss against the validation-selected classical model within each eight-stream cell on macOS. The last columns give mean absolute errors against the oracle at length 1,800. At the strong setting the instrument won {strong['wins']} of eight. Its mean absolute parameter errors, in the order coupling, absolute detuning, dephasing, damping and strength, were "
    + ", ".join(f"{v:.3f}" for v in strong["parameter_mae"])
    + f". In the longest IID cell the instrument won only once. Across all 216 streams, the platform changed {s['changed_winners']} instrument-versus-selected-classical winner labels and {s['changed_classical']} classical selections. Label digests verify that both platforms scored the same realized histories.",
)
fail = s["convergence"]["macos"]["synthetic"]
fl = s["convergence"]["linux"]["synthetic"]
prose(
    "convergence",
    "Across the synthetic runs, the four-start designs attempted 864 fits for each latent family on each machine. Numbers missing the declared stopping criterion on macOS/Linux were "
    + ", ".join(f"{k} {fail[k]['nonconverged']}/{fl[k]['nonconverged']}" for k in fail)
    + ". The protocol retained finite HMM candidates at the iteration cap and selected by validation. The instrument preferred converged candidates. These stopping records limit interpretation of relative performance under different computational budgets.",
)
t = m["defect"]["trace"]
fig, ax = plt.subplots(1, 2, figsize=(8, 2.65))
ax[0].semilogy(
    [r["step"] for r in t], [r["posterior_bear"] for r in t], color="#544071"
)
ax[0].axvline(m["defect"]["first_nonphysical"], ls=":", color="#9c752d")
ax[0].set(xlabel="Observed symbols", ylabel="Reference Bear population")
zoom = t[-15:]
for key, label, marker, col in [
    ("old_weight", "Legacy", "o", "#544071"),
    ("pop_weight", "Population", "+", "#9c752d"),
]:
    ax[1].plot(
        [r["step"] for r in zoom],
        [r[key] for r in zoom],
        color=col,
        label=label,
        marker=marker,
        ms=3,
        lw=1,
    )
ax[1].axhline(0, lw=0.6, color="black")
ax[1].legend(fontsize=8)
ax[1].set(xlabel="Observed symbols", ylabel="Observed-symbol probability")
for a in ax:
    a.spines[["right", "top"]].set_visible(False)
fig.tight_layout()
fig.savefig(paper / "figures/boundary-v03.png", dpi=200)
