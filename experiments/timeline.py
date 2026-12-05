"""Build point-in-time research timelines using coefficients selected on validation data."""

import csv, json
from pathlib import Path
import numpy as np
from .models import filtering, hidden, legacy_instrument as instrument
import quantum as q


def build(name, file, field, date):
    rows = list(csv.DictReader(open(file)))
    prices = np.array([float(r[field]) for r in rows])
    y = (np.diff(prices) < 0).astype(int)
    s = json.loads(Path("evidence/study.json").read_text())[name]
    out = []
    configs = {}
    for key, make in [("Instrument", instrument), ("HMM", hidden)]:
        best = min(s["runs"][key], key=lambda run: run["validation_logloss"])
        configs[key] = best["parameters"]
        m = make(best["parameters"])
        _, _, states = filtering(y, *m)
        projected = (1 + states[:, 3]) / 2 if key == "Instrument" else states[:, 0]
        out.append(projected.tolist())
    forecasts = {
        int(r["origin"]): r
        for r in csv.DictReader(open(f"evidence/predictions-{name}.csv"))
        if r["h"] == "1"
    }
    entries = []
    for i, row in enumerate(rows):
        x = i - 1
        valid = x >= s["test_start"]
        f = forecasts.get(x)
        entries.append(
            dict(
                at=row[date],
                price=prices[i],
                symbol=int(y[x]) if i else None,
                period=(
                    "context"
                    if i == 0
                    else (
                        "training"
                        if x < s["train_stop"]
                        else "validation" if not valid else "test"
                    )
                ),
                hmm_hidden0=out[1][x] if valid else None,
                quantum_basis0=out[0][x] if valid else None,
                forecast_hmm=float(f["HMM"]) if f else None,
                forecast_quantum=float(f["Instrument"]) if f else None,
            )
        )
    return dict(source=name, parameters=configs, observations=entries)


def main():
    ecb = build("ECB", "datasets/ecb-usd-eur.csv", "usd_per_eur", "date")
    sim = build("OrderFlow", "datasets/orderflow.csv", "price_ticks", "sim_ms")
    shock = json.loads(Path("evidence/interventions.json").read_text())[0]
    # Compare conditional direction log scores within each event-time segment without selecting on them.
    trades = sim["observations"]
    regions = []
    for after in (False, True):
        part = [
            x["symbol"]
            for x in trades
            if x["symbol"] is not None and (int(x["at"]) >= shock["simTime"]) == after
        ]
        regions.append(
            dict(
                after_news=after,
                changes=len(part),
                up_fraction=float(np.mean(np.array(part) == 0)) if part else None,
            )
        )
    Path("evidence/timeline.json").write_text(
        json.dumps(
            dict(
                ECB=ecb,
                OrderFlow=sim,
                intervention=dict(
                    event=shock["eventId"], time=shock["simTime"], regions=regions
                ),
            ),
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
