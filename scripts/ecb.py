"""Extract the two required fields from the ECB's downloadable history."""

import csv, hashlib, io, json, subprocess, zipfile
from pathlib import Path

url = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
raw = subprocess.check_output(["curl", "-fsSL", "--retry", "3", url])
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    rows = csv.DictReader(io.StringIO(z.read("eurofxref-hist.csv").decode("utf-8-sig")))
    selected = sorted(
        (r["Date"], r["USD"])
        for r in rows
        if "2016-01-01" <= r["Date"] <= "2024-12-31" and r["USD"] not in ("", "N/A")
    )
out = Path("datasets/ecb-usd-eur.csv")
with out.open("w") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "usd_per_eur"])
    writer.writerows(selected)
print(
    len(selected),
    selected[0][0],
    selected[-1][0],
    hashlib.sha256(out.read_bytes()).hexdigest(),
)
