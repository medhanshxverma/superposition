"""Fetch the protocol's two dated extracts with source and derivative hashes."""

import csv, hashlib, io, json, subprocess, sys
from datetime import date, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

BTC_REV = "f1a36afb962731c387bb03982758ab0103063da5"


def fetch(url):
    data = subprocess.check_output(["curl", "-fLsS", "--retry", "3", url])
    return data, dict(url=url, sha256=hashlib.sha256(data).hexdigest())


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name in ["Treasury10", "BTC"]:
        rows = []
        sources = []
        if name == "Treasury10":
            for yr in range(2019, 2026):
                url = (
                    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value="
                    + str(yr)
                )
                raw, source = fetch(url)
                sources.append(source)
                for record in ET.fromstring(raw).findall(".//{*}properties"):
                    day = record.findtext("{*}NEW_DATE")[:10]
                    rate = record.findtext("{*}BC_10YEAR")
                    if rate:
                        rows.append((day, rate))
                assert sum(d.startswith(str(yr)) for d, _ in rows) >= 230
            field = "BC_10YEAR"
        else:
            raw, source = fetch(
                "https://raw.githubusercontent.com/coinmetrics/data/"
                + BTC_REV
                + "/csv/btc.csv"
            )
            sources.append(source)
            reader = csv.DictReader(io.StringIO(raw.decode()))
            field = (
                "PriceUSD" if "PriceUSD" in reader.fieldnames else "ReferenceRateUSD"
            )
            rows = [
                (r["time"][:10], r[field])
                for r in reader
                if "2019-01-01" <= r["time"][:10] <= "2025-12-31" and r[field]
            ]
            assert len(rows) == (date(2026, 1, 1) - date(2019, 1, 1)).days
        rows.sort()
        assert len(dict(rows)) == len(rows) and all(float(x) > 0 for _, x in rows)
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["date", field])
        w.writerows(rows)
        data = buf.getvalue().encode()
        dest = out / (name + ".csv")
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError("New vintage requires a separate output directory")
        dest.write_bytes(data)
        manifest[name] = dict(
            field=field,
            sources=sources,
            first=rows[0][0],
            last=rows[-1][0],
            rows=len(rows),
            sha256=hashlib.sha256(data).hexdigest(),
        )
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
