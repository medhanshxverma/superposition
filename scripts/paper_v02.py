"""Typeset v0.2 manuscript tables directly from the published evidence."""

import json
from pathlib import Path

root = Path("evidence/v02")
historical = json.loads((root / "historical.json").read_text())
summary = json.loads((root / "summary.json").read_text())


def tabulate(name, head, rows):
    lines = [
        r"\begin{tabular}{l" + "r" * (len(head) - 1) + "}",
        r"\toprule",
        " & ".join(head) + r" \\",
        r"\midrule",
    ]
    lines += [" & ".join(row) + r" \\" for row in rows]
    Path(f"paper/v02-{name}.tex").write_text(
        "\n".join(lines + [r"\bottomrule", r"\end{tabular}"]) + "\n"
    )


def cell(x):
    return f"{x:.6f}" if isinstance(x, float) else r"$\infty$"


samples = [historical[name + "-1"] for name in ["GBP", "JPY", "US-equity"]]
lookup = [
    {r["model"]: r["logloss"] for r in s["scores"] if r["h"] == 1} for s in samples
]
tabulate(
    "scores",
    ["Model", "GBP", "JPY", "US equity"],
    [[m.replace("%", r"\%"), *[cell(v[m]) for v in lookup]] for m in lookup[0]],
)
rows = []
for s in samples:
    u = s["uncertainty"][0]
    i = u["intervals"][1]
    rows.append(
        [
            s["name"],
            str(i["block"]),
            cell(u["delta"]),
            f"[{i['lo']:.6f}, {i['hi']:.6f}]",
            f"[{i['family_lo']:.6f}, {i['family_hi']:.6f}]",
        ]
    )
tabulate(
    "intervals",
    ["Series", "Block", r"Mean $\Delta$", "95\\% interval", "Adjusted interval"],
    rows,
)
items = summary["synthetic_summary"]
rows = []
for a, b in zip(items[::2], items[1::2]):
    assert a["generator"] == b["generator"] and (a["n"], b["n"]) == (400, 1200)
    rows.append(
        [
            a["generator"],
            str(a["wins"]),
            f"{a['mean']:+.4f}",
            str(b["wins"]),
            f"{b['mean']:+.4f}",
            f"{b['oracle_mae']['HMM']:.4f}",
            f"{b['oracle_mae']['Instrument']:.4f}",
        ]
    )
tabulate(
    "recovery",
    [
        "Generator",
        "Wins 400",
        r"$\Delta$ 400",
        "Wins 1200",
        r"$\Delta$ 1200",
        "HMM MAE",
        "Inst. MAE",
    ],
    rows,
)
