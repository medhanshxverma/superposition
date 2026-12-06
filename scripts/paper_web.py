"""Typeset the same manuscript as HTML with native MathML and a linked table of contents."""

import subprocess
from pathlib import Path
import pypandoc

root = Path.cwd()
converted = subprocess.check_output(
    [
        pypandoc.get_pandoc_path(),
        "main.tex",
        "--from=latex",
        "--to=html5",
        "--mathml",
        "--citeproc",
        "--bibliography=references.bib",
        "--section-divs",
        "--wrap=none",
    ],
    cwd="paper",
    text=True,
)
import re

converted = converted.replace(
    '<img src="figures/split.png"',
    '<img alt="Bull population across twelve unmeasured evolution steps for three dephasing strengths" src="figures/split.png"',
).replace(
    '<img src="figures/uncertainty.png"',
    '<img alt="Paired instrument minus HMM log-loss differences and moving-block intervals across nine series" src="figures/uncertainty.png"',
)

converted = converted.replace(
    '<img src="figures/seed-differences.png"',
    '<img alt="Six seed-level log-loss differences per generator, compared at 400 and 1200 observations" src="figures/seed-differences.png"',
)

converted = converted.replace('<img src="figures/boundary-v03.png"', '<img alt="Positive reference Bear population and the failing legacy outcome weight at observation 193" src="figures/boundary-v03.png"')
links = re.findall(
    r'<section id="([^"]+)"[^>]*>\s*<h1[^>]*>(.*?)</h1>', converted, re.S
)
toc = (
    "<ul>"
    + "".join(
        '<li><a href="#' + key + '">' + re.sub("<[^>]*>", "", name) + "</a></li>"
        for key, name in links
    )
    + "</ul>"
)
html = (
    """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Beyond the Transition Matrix · Superposition</title><link rel="stylesheet" href="style.css"><link rel="icon" href="mark.svg"></head><body><header><a class="brand" href="index.html"><img alt="" src="mark.svg">superposition.</a><a href="working-paper.pdf">Download v0.4 PDF</a></header><main class="paper"><p class="eyebrow">Independent working paper · v0.4 · December 2026</p><h1>Beyond the Transition Matrix</h1><p class="deck">Identifiability and Predictive Evaluation of Quantum-Inspired Financial Regime Models</p><p>Medhansh Verma · Original TJ Quantum Lab research. AI-assisted audit, implementation and extensions.</p><details><summary>Contents</summary>"""
    + toc
    + """</details><p><a href="index.html#split">Run the Split Experiment</a> · <a href="mentor-brief.pdf">Two-page mentor brief</a> · <a href="replication.md">Replication guide</a> · <a href="working-paper-v0.3.0.pdf">Archived v0.3 paper</a> · <a href="working-paper-v0.1.0.pdf">Archived v0.1 paper</a> · <a href="working-paper-v0.2.0.pdf">Archived v0.2 paper</a> · <a href="index.html#forecast">Inspect forecast evidence</a></p>"""
    + converted
    + """</main></body></html>"""
)
# Pandoc treats the LaTeX abstract as front matter without a standalone template.
src = Path("paper/main.tex").read_text()
abstract = src.split(r"\begin{abstract}")[1].split(r"\end{abstract}")[0].strip()
html = html.replace("<details>", "<h2>Abstract</h2><p>" + abstract + "</p><details>", 1)
Path("web/paper.html").write_text(html)
