"""Freeze licensed fields only. Re-fetch into a new directory when comparing vintages."""

import csv
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from datetime import date
from pathlib import Path
import pandas as pd


def fetch(url):
    return subprocess.check_output(["curl", "-fsSL", "--retry", "3", url])


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    fx = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
    equity = "https://www.macrohistory.net/app/download/9834512469/JSTdatasetR6.dta?t=1763503850"
    manifest = {}
    for source, url in [("ECB", fx), ("JST", equity)]:
        raw = fetch(url)
        if source == "ECB":
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                rows = list(
                    csv.DictReader(
                        io.StringIO(
                            archive.read("eurofxref-hist.csv").decode("utf-8-sig")
                        )
                    )
                )
            cols = {
                k: sorted(
                    (r["Date"], r[k])
                    for r in rows
                    if "2004-01-01" <= r["Date"] <= "2024-12-31"
                    and r[k] not in ("", "N/A")
                )
                for k in ("GBP", "JPY")
            }
        else:
            df = pd.read_stata(io.BytesIO(raw), convert_categoricals=False)
            sub = df[(df.iso == "USA") & df.year.between(1872, 2015)].sort_values(
                "year"
            )
            assert list(sub.year) == list(range(1872, 2016)) and sub.eq_tr.notna().all()
            cols = {
                "US-equity": [
                    (str(int(r.year)) + "-12-31", format(r.eq_tr, ".17g"))
                    for r in sub.itertuples()
                ]
            }
        for key, obs in cols.items():
            buf = io.StringIO()
            w = csv.writer(buf, lineterminator="\n")
            w.writerow(["period_end", "total_return" if source == "JST" else "fixing"])
            w.writerows(obs)
            payload = buf.getvalue().encode()
            file = out / (key + ".csv")
            if file.exists() and file.read_bytes() != payload:
                raise ValueError("Vintage differs; use a new output directory")
            file.write_bytes(payload)
            manifest[key] = dict(
                source=url,
                raw_sha256=hashlib.sha256(raw).hexdigest(),
                extract_sha256=hashlib.sha256(payload).hexdigest(),
                first=obs[0][0],
                last=obs[-1][0],
                observations=len(obs),
                retrieved=str(date.today()),
                license=(
                    "CC BY-NC-SA 4.0"
                    if source == "JST"
                    else "ECB copyright and acknowledged reuse"
                ),
            )
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "datasets/v02"))
