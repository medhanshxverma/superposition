"""Assemble an isolated static site using explicit evidence and public assets."""

from pathlib import Path
import shutil, sys

out = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
out.mkdir(parents=True, exist_ok=True)
shutil.copytree("web", out, dirs_exist_ok=True)
(out / "data").mkdir(exist_ok=True)
for f in [
    *Path("evidence").glob("predictions-*.csv"),
    *(
        Path("evidence") / n
        for n in [
            "study.json",
            "audit.json",
            "advanced.json",
            "js-parity.json",
            "diagnostics.json",
            "timeline.json",
            "historical-windows.json",
            "qutrit-states.json",
            "robustness.json",
            "performance.json",
        ]
    ),
    "datasets/ecb-usd-eur.csv",
    "archive/recorded/rolling_parameter_fits.csv",
]:
    shutil.copy(f, out / "data")
shutil.copytree("archive", out / "archive", dirs_exist_ok=True)
shutil.copytree("paper/figures", out / "figures", dirs_exist_ok=True)
shutil.copy("paper/main.pdf", out / "working-paper.pdf")
(out / ".nojekyll").touch()

shutil.copytree("evidence/v02", out / "data/v02", dirs_exist_ok=True)
shutil.copytree("datasets/v02", out / "data/v02/sources", dirs_exist_ok=True)
shutil.copy("paper/v0.1.0.pdf", out / "working-paper-v0.1.0.pdf")
shutil.copy("PROTOCOL-V02.md", out / "data/v02/protocol.md")

shutil.copytree("evidence/v03", out / "data/v03", dirs_exist_ok=True)
shutil.copytree("datasets/v03", out / "data/v03/sources", dirs_exist_ok=True)
shutil.copy("PROTOCOL-V03.md", out / "data/v03/protocol.md")
shutil.copy("paper/v0.2.0.pdf", out / "working-paper-v0.2.0.pdf")

shutil.copytree("evidence/v04", out / "data/v04", dirs_exist_ok=True)
shutil.copy("PROTOCOL-V04.md", out / "data/v04/protocol.md")
shutil.copy("paper/v0.3.0.pdf", out / "working-paper-v0.3.0.pdf")

shutil.copy("paper/mentor-v04.pdf", out / "mentor-brief.pdf")
shutil.copy("docs/REPLICATION-V04.md", out / "replication.md")
