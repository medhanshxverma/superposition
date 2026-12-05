"""Run the matching pinned OrderFlow checkout and retain only trade events and interventions."""

import csv, json, subprocess, sys, tempfile
from pathlib import Path

repo = Path(sys.argv[1]).resolve()
pin = "073ac22f38819fa205a4d81418ac2931dc9bb865"
if (
    subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip()
    != pin
):
    raise ValueError("Wrong OrderFlow revision")
with tempfile.TemporaryDirectory() as tmp:
    events = Path(tmp) / "events"
    summary = subprocess.check_output(
        [
            "node",
            repo / "orbit/headless.mjs",
            "--config",
            "datasets/orderflow-config.json",
            "--steps",
            "10000",
            "--events",
            events,
        ]
    )
    Path("evidence/orderflow-run.json").write_bytes(summary)
    rows = [json.loads(r) for r in events.read_text().splitlines()]
with open("datasets/orderflow.csv", "w") as f:
    out = csv.writer(f)
    out.writerow(["event_id", "sim_ms", "price_ticks"])
    out.writerows(
        (r["eventId"], r["simTime"], r["price"])
        for r in rows
        if r["eventType"] == "trade"
    )
Path("evidence/interventions.json").write_text(
    json.dumps([r for r in rows if r["eventType"] == "synthetic-news"], indent=2)
)
