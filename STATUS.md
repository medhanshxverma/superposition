# Release status

The initial research release includes original recovery, the mathematical audit, classical and instrument likelihood models, an exploratory ECB study, an OrderFlow run, the working paper, numerical evidence and interactive laboratory. The public deployment is the repository's GitHub Pages site. See ACCEPTANCE.md for limitations and evidence links.

For a fresh copy, follow the commands in README.md. Build from committed results with python scripts/build.py dist and serve dist over HTTP. Regenerate filtered market views with python -m experiments.timeline after the primary study. For future research, collect prospectively licensed independent market samples before inspecting their outcomes and repeat synthetic recovery across seeds.
