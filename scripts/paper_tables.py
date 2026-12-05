import json
from pathlib import Path

study = json.loads(Path("evidence/study.json").read_text())


def fmt(v):
    return f"{v:.6f}" if isinstance(v, float) else r"$\infty$"


def tab(name, head, rows):
    lines = [
        r"\begin{tabular}{" + "l" + "r" * (len(head) - 1) + "}",
        r"\toprule",
        " & ".join(head) + r" \\",
        r"\midrule",
    ]
    lines.extend(" & ".join(row) + r" \\" for row in rows)
    Path("paper/" + name + ".tex").write_text(
        "\n".join(lines + [r"\bottomrule", r"\end{tabular}"]) + "\n"
    )


tab(
    "historical",
    ["Model", "Log loss", "Brier"],
    [
        [r["model"], fmt(r["logloss"]), fmt(r["brier"])]
        for r in study["ECB"]["results"]
        if r["h"] == 1
    ],
)
rows = []
for k in study:
    records = {r["model"]: r for r in study[k]["results"] if r["h"] == 1}
    rows.append(
        [
            k,
            str(records["Instrument"]["n"]),
            *[fmt(records[m]["logloss"]) for m in ["Markov 2", "HMM", "Instrument"]],
        ]
    )
tab(
    "recovery",
    ["Generator / series", "Origins", "Order two", "HMM", "Instrument"],
    rows,
)
