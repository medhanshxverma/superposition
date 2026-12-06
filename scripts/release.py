"""Create source and public-site archives from one verified committed tree."""

import argparse
import hashlib
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("version")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    version = args.version
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if subprocess.check_output(["git", "status", "--porcelain"], text=True).strip():
        raise SystemExit("Commit the release inputs before packaging")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    source = out / f"superposition-{version}-source.zip"
    site = out / f"superposition-{version}-site.zip"
    paper = out / f"superposition-{version}-working-paper.pdf"
    subprocess.run(
        [
            "git",
            "archive",
            "--format=zip",
            f"--prefix=superposition-{version}/",
            "-o",
            source,
            sha,
        ],
        check=True,
    )
    with tempfile.TemporaryDirectory() as tmp:
        build = Path(tmp) / "site"
        subprocess.run([sys.executable, "scripts/build.py", build], check=True)
        with zipfile.ZipFile(site, "w") as z:
            for f in sorted(build.rglob("*")):
                if f.is_file():
                    info = zipfile.ZipInfo(
                        f.relative_to(build).as_posix(), (2000, 1, 1, 0, 0, 0)
                    )
                    info.external_attr = 0o100644 << 16
                    z.writestr(
                        info,
                        f.read_bytes(),
                        compress_type=zipfile.ZIP_DEFLATED,
                        compresslevel=9,
                    )
    shutil.copyfile("paper/main.pdf", paper)
    assets = [source, site, paper]
    if version == "v0.4.0":
        evidence = out / f"superposition-{version}-evidence.zip"
        subprocess.run(
            [
                "git",
                "archive",
                "--format=zip",
                "-o",
                str(evidence),
                sha,
                "evidence/v04",
                "datasets/v04",
                "experiments/initializations_v03.json",
                "PROTOCOL-V04.md",
                "ACCEPTANCE.md",
                "docs/REPLICATION-V04.md",
            ],
            check=True,
        )
        brief = out / f"superposition-{version}-mentor-brief.pdf"
        guide = out / f"superposition-{version}-replication-guide.md"
        shutil.copyfile("paper/mentor-v04.pdf", brief)
        shutil.copyfile("docs/REPLICATION-V04.md", guide)
        assets.extend([evidence, brief, guide])
    elif (Path("evidence/v03") / "summary.json").exists():
        evidence = out / f"superposition-{version}-evidence.zip"
        subprocess.run(
            [
                "git",
                "archive",
                "--format=zip",
                "-o",
                str(evidence),
                sha,
                "evidence/v03",
                "datasets/v03",
                "PROTOCOL-V03.md",
                "ACCEPTANCE.md",
                "docs/MENTOR-REVIEW-V03.md",
                "experiments/initializations_v03.json",
                "tests/fixtures/gbp-rounded-maps.json",
            ],
            check=True,
        )
        assets.append(evidence)
        brief = out / f"superposition-{version}-mentor-brief.md"
        text = Path("docs/MENTOR-REVIEW-V03.md").read_text()
        repository = f"https://github.com/medhanshxverma/superposition/blob/{version}/"
        brief.write_text(text.replace("](../", "](" + repository))
        assets.append(brief)
    manifest = out / "SHA256SUMS.txt"
    manifest.write_text(
        "".join(
            hashlib.sha256(f.read_bytes()).hexdigest() + "  " + f.name + "\n"
            for f in assets
        )
    )
    print(sha, manifest)


if __name__ == "__main__":
    main()
