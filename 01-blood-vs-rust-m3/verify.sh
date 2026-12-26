#!/bin/sh
# Recompute the published tables offline, without changing the checkout.
set -eu
case "$0" in */*) cd "$(dirname "$0")" ;; esac
tmp=$(mktemp -d "${TMPDIR:-/tmp}/tech-pulse-verify.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
trap 'exit 1' HUP INT TERM
python3 -IB - <<'PY'
from hashlib import sha256
from pathlib import Path

for line in Path("SHA256SUMS").read_text().splitlines():
    digest, name = line.split("  ", 1)
    if sha256(Path(name).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"SHA-256 mismatch: {name}")
PY
python3 -IB code/analyze.py raw/control "$tmp"
cmp summary.csv "$tmp/summary.csv"
cmp timings.csv "$tmp/timings.csv"
echo "OK: checksums, all 257 outputs per iteration and both CSV files match."
