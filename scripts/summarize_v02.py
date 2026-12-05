"""Summarize platform replication and fit diagnostics from committed raw records."""

import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean

root = Path("evidence/v02")


def read(folder, name):
    return json.loads((folder / (name + ".json")).read_text())


def fit_report(entries):
    report = {}
    for family in ["HMM", "Instrument"]:
        fits = [r["fits"][family] for r in entries]
        runs = [r for f in fits for r in f["runs"]]
        report[family] = {
            "attempts": len(runs),
            "nonconverged": sum(not r["converged"] for r in runs),
            "fallback": sum(f["fallback"] for f in fits),
            "messages": dict(Counter(r["message"] for r in runs)),
            "winning_starts_zero_based": dict(Counter(f["winner"] for f in fits)),
            "largest_validation_spread": max(
                max(v) - min(v)
                for f in fits
                if (
                    v := [
                        r["validation"]
                        for r in f["runs"]
                        if r["validation"] is not None
                    ]
                )
            ),
        }
    return report


def main():
    mac, linux = root, root / "linux"
    hist, other = [read(folder, "historical") for folder in [mac, linux]]
    rec, repeat = [read(folder, "recovery") for folder in [mac, linux]]
    result = {"replication_run": 47568345603, "fits": {}, "historical": {}}
    for label, h, r in [("macos", hist, rec), ("linux", other, repeat)]:
        result["fits"][label] = {
            "historical": fit_report(h.values()),
            "synthetic": fit_report(r),
        }
    for key, entry in hist.items():
        with (mac / f"predictions-{key}.csv").open() as a, (
            linux / f"predictions-{key}.csv"
        ).open() as b:
            ref, cmp = list(csv.DictReader(a)), list(csv.DictReader(b))
        assert len(ref) == len(cmp)
        by_model = {k: 0 for k in list(ref[0])[4:]}
        for x, y in zip(ref, cmp):
            assert all(x[k] == y[k] for k in ["origin", "target", "h", "symbol"])
            for m in by_model:
                by_model[m] = max(by_model[m], abs(float(x[m]) - float(y[m])))
        result["historical"][key] = {
            "max_probability_by_model": by_model,
            "one_step_delta": [
                entry["uncertainty"][0]["delta"],
                other[key]["uncertainty"][0]["delta"],
            ],
        }
    for a, b in zip(rec, repeat, strict=True):
        assert all(a[k] == b[k] for k in ["generator", "n", "seed"])
    result["synthetic_replication"] = {
        "max_absolute_delta_difference": max(
            abs(a["delta"] - b["delta"]) for a, b in zip(rec, repeat)
        ),
        "changed_winner_count": sum(
            (a["delta"] < 0) != (b["delta"] < 0) for a, b in zip(rec, repeat)
        ),
        "different_start_selections": {
            m: sum(
                a["fits"][m]["winner"] != b["fits"][m]["winner"]
                for a, b in zip(rec, repeat)
            )
            for m in ["HMM", "Instrument"]
        },
    }
    result["synthetic_summary"] = []
    for g in dict.fromkeys(r["generator"] for r in rec):
        for n in [400, 1200]:
            rows = [r for r in rec if r["generator"] == g and r["n"] == n]
            values = [r["delta"] for r in rows]
            result["synthetic_summary"].append(
                dict(
                    generator=g,
                    n=n,
                    wins=sum(d < 0 for d in values),
                    mean=mean(values),
                    min=min(values),
                    max=max(values),
                    oracle_mae={
                        m: mean(r["oracle_mae"][m] for r in rows)
                        for m in ["HMM", "Instrument"]
                    },
                )
            )
    (root / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
