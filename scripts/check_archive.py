"""Check public research provenance and the recorded evidence used in the manuscript."""

import hashlib, json
from pathlib import Path


def check():
    ledger = json.loads(Path("archive/ledger.json").read_text())
    for name, entry in ledger["files"].items():
        assert (
            hashlib.sha256((Path("archive/recorded") / name).read_bytes()).hexdigest()
            == entry["public_sha256"]
        )
    cells = json.loads(
        Path("archive/recorded/quantum_bull_bear_colab.ipynb").read_text()
    )["cells"]
    for i, terms in [
        (5, ["5341", "2956", "2385"]),
        (7, ["'BB': 1610", "'BD': 1346", "'DB': 1346", "'DD': 1038"]),
        (11, ["4.0761532677112426e-05", "0.10294117647058823"]),
        (15, ["0.0003678397305559283", "0.00043180810156421596"]),
        (17, ["0.00032347052690342114"]),
    ]:
        text = "".join("".join(o.get("text", [])) for o in cells[i]["outputs"])
        assert all(t in text for t in terms)
    return ledger


if __name__ == "__main__":
    print(
        "Verified public archive hashes and original recorded outputs",
        len(check()["files"]),
    )
