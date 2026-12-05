"""Scan every public Git blob in reachable history for private paths, credentials and forbidden artifacts."""

import re, subprocess
from pathlib import Path

forbidden = re.compile(
    r"(^|/)(qlabqfinance|\.ipynb_checkpoints|__MACOSX|\.DS_Store|__pycache__|node_modules|\.env)(/|$)|quantum_bull_bear\.zip$"
)
signatures = [
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    rb"gh[pousr]_[A-Za-z0-9]{30,}",
    rb"github_pat_[A-Za-z0-9_]{40,}",
    rb"AKIA[A-Z0-9]{16}",
    rb"/Users/[a-zA-Z0-9][a-zA-Z0-9_.-]+/",
    rb"/home/[a-zA-Z0-9][a-zA-Z0-9_.-]+/",
]


def scan():
    refs = subprocess.check_output(
        ["git", "rev-list", "--objects", "--all"], text=True
    ).splitlines()
    count = 0
    for line in refs:
        oid, _, name = line.partition(" ")
        if not name:
            continue
        if forbidden.search(name):
            raise ValueError("Forbidden repository entry: " + name)
        if (
            subprocess.check_output(["git", "cat-file", "-t", oid], text=True).strip()
            != "blob"
        ):
            continue
        count += 1
        raw = subprocess.check_output(["git", "cat-file", "blob", oid])
        if any(re.search(s, raw) for s in signatures):
            raise ValueError("Private path or potential credential in " + name)
    print(
        f"Scanned {count} reachable blobs; no matched forbidden names, private paths or credential signatures."
    )


if __name__ == "__main__":
    scan()
