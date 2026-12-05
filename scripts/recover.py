"""Allowlisted recovery. Invoke with a directory containing both immutable inputs."""

import base64
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from PIL import Image

source = Path(sys.argv[1])
target = Path("archive/recorded")
target.mkdir(parents=True, exist_ok=True)
digest = lambda data: hashlib.sha256(data).hexdigest()
zip_path = source / "quantum_bull_bear.zip"
colab = source / "quantum_bull_bear_colab.ipynb"
ledger = {
    "inputs": {f.name: digest(f.read_bytes()) for f in (zip_path, colab)},
    "files": {},
}
with zipfile.ZipFile(zip_path) as bundle:
    ledger["zip_entries"] = len(bundle.infolist())
    members = {
        Path(n).name: bundle.read(n)
        for n in bundle.namelist()
        if re.fullmatch(r"quantum_bull_bear/[^/.][^/]*\.(?:csv|png|ipynb)", n)
    }
members[colab.name] = colab.read_bytes()
for name, data in members.items():
    item = ledger["files"][name] = {"original_sha256": digest(data)}
    if name.endswith(".png"):
        im = Image.open(io.BytesIO(data)).convert("RGB")
        item.update(size=im.size, extrema=im.getextrema())
    if name.endswith(".ipynb"):
        nb = json.loads(data)
        nb["metadata"] = {
            "kernelspec": {
                "name": "python3",
                "language": "python",
                "display_name": "Python 3",
            }
        }
        for i, c in enumerate(nb["cells"]):
            c["metadata"] = {}
            if c["cell_type"] == "code":
                for j, o in enumerate(c["outputs"]):
                    png = o.get("data", {}).get("image/png")
                    if png:
                        f = f"{Path(name).stem}-cell{i}-out{j}.png"
                        (target / f).write_bytes(base64.b64decode(png))
                    if "metadata" in o:
                        o["metadata"] = {}
                # Short notebook cell 1 includes individual vendor records in its saved preview.
                if name.startswith("short_term") and i == 1:
                    c["outputs"] = []
            # Remove personal mount configuration and machine-specific paths from public copies.
            s = json.dumps(c, ensure_ascii=False)
            s = re.sub(r"/content/drive/MyDrive[^\s\"'\\]*", "REDACTED_PROJECT_DIR", s)
            s = re.sub(r"/Users/[^\s\"'\\]*", "REDACTED_LOCAL_PATH", s)
            nb["cells"][i] = json.loads(s)
        data = (json.dumps(nb, indent=1, ensure_ascii=False) + "\n").encode()
    (target / name).write_bytes(data)
    item["public_sha256"] = digest(data)
Path("archive/ledger.json").write_text(json.dumps(ledger, indent=2) + "\n")
