"""Verify every held-out score and build the v0.3 cross-platform comparison."""

import csv, json
from pathlib import Path
import numpy as np
from experiments.validation_v03 import intervals
from experiments.models import logloss

ROOT = Path("evidence/v03")


def read(os, key):
    return json.loads((ROOT / os / (key + ".json")).read_text())


def maximum(a, b):
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b))))


def verify(os):
    h = read(os, "historical")
    for name, r in h.items():
        with (ROOT / os / (name + ".csv")).open() as f:
            rows = list(csv.DictReader(f))
        with Path("datasets/v03", name + ".csv").open() as f:
            orig = list(csv.reader(f))[1:]
        expected = [
            (a[0], b[0], int(float(b[1]) < float(a[1])))
            for a, b in zip(orig, orig[1:])
            if a[0] >= "2025-01-01"
        ]
        assert expected == [(v["origin"], v["target"], int(v["symbol"])) for v in rows]
        y = np.array([x[-1] for x in expected])
        losses = {}
        for m, sc in r["scores"].items():
            p = np.array([float(x[m]) for x in rows])
            assert ((0 <= p) & (p <= 1)).all()
            losses[m] = logloss(p, y)
            assert abs(sc["logloss"] - losses[m].mean()) < 1e-12
            assert abs(sc["brier"] - np.mean((p - (y == 0)) ** 2)) < 1e-12

        def valid(m):
            fit = r["fits"][m]
            return fit["runs"][fit["selected"]]["validation"]

        assert (
            min((m for m in r["fits"] if m != "Instrument"), key=valid)
            == r["classical"]
        )
        diff = losses["Instrument"] - losses[r["classical"]]
        assert abs(diff.mean() - r["delta"]) < 1e-12
        for a, b in zip(intervals(diff), r["intervals"]):
            np.testing.assert_allclose(a["adjusted"], b["adjusted"], atol=1e-12)
            np.testing.assert_allclose(a["ordinary"], b["ordinary"], atol=1e-12)
    return h


def summarize():
    sides = ["macos", "linux"]
    hist = [verify(s) for s in sides]
    verify("linux-repeat")
    a, b = [read(s, "review") for s in sides]
    ca, cb = [read(s, "controls") for s in sides]
    pairs = list(zip(a["gbp"]["fixed"], b["gbp"]["fixed"]))
    assert all(x["parameters"] == z["parameters"] for x, z in pairs)
    fixed = {
        k: max(maximum(x[k], z[k]) for x, z in pairs)
        for k in [
            "legacy",
            "stable",
            "density",
            "analytic",
            "legacy_fd",
            "density_fd",
            "last_p",
        ]
    }
    fixed["max_python_jit_gap"] = max(
        abs(x["legacy"] - x["legacy_python"]) for pair in pairs for x in pair
    )
    fixed["max_analytic_vs_density_fd"] = max(
        maximum(x["analytic"], x["density_fd"]) for pair in pairs for x in pair
    )
    coupling = list(zip(ca["shared"], cb["shared"]))
    control = {
        k: max(maximum(x[k], z[k]) for x, z in coupling)
        for k in ["local", "frozen", "local_fd", "frozen_fd"]
    }
    control["max_map_entry_change"] = max(max(z["map_errors"]) for z in cb["shared"])
    traces = {}
    for i, (x, z) in enumerate(zip(a["gbp"]["runs"], b["gbp"]["runs"])):
        assert x["method"] == z["method"] and (
            x["method"] == "Archived FD" or x["start"] == z["start"]
        )
        gaps = [
            maximum(p["parameters"], q["parameters"])
            for p, q in zip(x["trace"], z["trace"])
        ]
        traces.setdefault(x["method"], []).append(
            dict(
                start=x["start_id"],
                initial_gap=maximum(x["start"], z["start"]),
                first_gap_above_1e_6=next(
                    (i for i, g in enumerate(gaps) if g > 1e-6), None
                ),
                final_parameter_gap=maximum(x["parameters"], z["parameters"]),
                final_train_gap=abs(x["train"] - z["train"]),
            )
        )
    historic = {}
    for idx, os in enumerate(sides):
        r = [a, b][idx]
        baseline = json.loads(
            Path(
                "evidence/v02", ("" if idx == 0 else "linux"), "historical.json"
            ).read_text()
        )["GBP-1"]
        win = r["gbp"]["runs"][r["gbp"]["selected"]["Archived FD"]]
        historic[os] = dict(
            archived_winner=baseline["fits"]["Instrument"]["winner"],
            replay_winner=win["start_id"],
            heldout_difference=win["test"]
            - next(
                sc["logloss"]
                for sc in baseline["scores"]
                if sc["h"] == 1 and sc["model"] == "Instrument"
            ),
            methods={
                k: r["gbp"]["runs"][i]["start_id"]
                for k, i in r["gbp"]["selected"].items()
            },
        )
    rec = [read(s, "recovery") for s in sides]
    assert len({tuple(r["stream"]) for r in rec[0]}) == 216
    group = []
    for gen in dict.fromkeys(r["generator"] for r in rec[0]):
        for n in (300, 900, 1800):
            rows = [r for r in rec[0] if r["n"] == n and r["generator"] == gen]
            diffs = [
                r["scores"]["Instrument"]["logloss"]
                - r["scores"][r["classical"]]["logloss"]
                for r in rows
            ]
            params = [
                r["fits"]["Instrument"]["runs"][r["fits"]["Instrument"]["selected"]][
                    "parameters"
                ]
                for r in rows
            ]
            true = rows[0]["true_parameters"]
            group.append(
                dict(
                    generator=gen,
                    n=n,
                    wins=sum(v < 0 for v in diffs),
                    delta=np.mean(diffs),
                    range=[min(diffs), max(diffs)],
                    oracle_instrument=np.mean(
                        [r["scores"]["Instrument"]["oracle_mae"] for r in rows]
                    ),
                    oracle_classical=np.mean(
                        [r["scores"][r["classical"]]["oracle_mae"] for r in rows]
                    ),
                    parameter_mae=(
                        np.abs(np.array(params) - true).mean(axis=0).tolist()
                        if true
                        else None
                    ),
                )
            )
    flips = 0
    changed = 0
    for x, z in zip(*rec):
        assert x["stream"] == z["stream"] and x["symbols_sha256"] == z["symbols_sha256"]

        def wins(r):
            return (
                r["scores"]["Instrument"]["logloss"]
                < r["scores"][r["classical"]]["logloss"]
            )

        flips += wins(x) != wins(z)
        changed += x["classical"] != z["classical"]
    failures = {}
    for os, rs, h in zip(sides, rec, hist):
        failures[os] = {}
        for kind, entries in [("synthetic", rs), ("historical", list(h.values()))]:
            fail = {}
            for model in ["Instrument", "HMM 2", "HMM 3", "HMM 4"]:
                runs = [a for r in entries for a in r["fits"][model]["runs"]]
                fail[model] = dict(
                    attempts=len(runs),
                    nonconverged=sum(not a["converged"] for a in runs),
                    fallbacks=sum(r["fits"][model]["fallback"] for r in entries),
                )
            failures[os][kind] = fail
    return dict(
        fixed=fixed,
        shared_maps=control,
        traces=traces,
        archived=historic,
        synthetic=group,
        changed_winners=flips,
        changed_classical=changed,
        convergence=failures,
        fresh={
            k: {
                s: dict(
                    comparator=h[k]["classical"],
                    delta=h[k]["delta"],
                    interval=h[k]["intervals"][1],
                )
                for s, h in zip(sides, hist)
            }
            for k in hist[0]
        },
    )


if __name__ == "__main__":
    (ROOT / "summary.json").write_text(json.dumps(summarize(), indent=2) + "\n")
