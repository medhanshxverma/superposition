"""Rebuild the frozen noncommercial ETH derivative from the archived community API response."""

import csv
import hashlib
import io
import json
from datetime import date, timedelta
from pathlib import Path
import sys
from scripts.acquire_v03 import fetch

URL = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=eth&metrics=PriceUSD&start_time=2018-01-01&end_time=2026-06-30&frequency=1d&page_size=10000"


def acquire(out):
    raw = Path("datasets/v04/community-response.json").read_bytes()
    source = dict(url=URL, sha256=hashlib.sha256(raw).hexdigest())
    rows = [(r["time"][:10], r["PriceUSD"]) for r in json.loads(raw)["data"]]
    first, end = date(2018, 1, 1), date(2026, 7, 1)
    dates = [(first + timedelta(days=i)).isoformat() for i in range((end - first).days)]
    assert [d for d, _ in rows] == dates and all(float(p) > 0 for _, p in rows)
    out.mkdir(parents=True, exist_ok=True)
    data = ("date,PriceUSD\n" + "".join(f"{d},{p}\n" for d, p in rows)).encode()
    path = out / "ETH.csv"
    if path.exists() and path.read_bytes() != data:
        raise ValueError("Frozen derivative mismatch")
    path.write_bytes(data)
    (out / "manifest.json").write_text(
        json.dumps(
            dict(
                source=source,
                rows=len(rows),
                sha256=hashlib.sha256(data).hexdigest(),
                credit="Coin Metrics Community Data",
                license="https://creativecommons.org/licenses/by-nc/4.0/",
                change="Selected UTC date and PriceUSD for frozen research period",
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    acquire(Path(sys.argv[1]))
