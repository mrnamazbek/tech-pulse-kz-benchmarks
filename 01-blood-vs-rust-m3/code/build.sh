#!/bin/sh
set -eu
: "${RUSTC:=rustc}"
: "${BLOOD:=blood}"
mkdir -p work
python3 -IB code/variants.py
"$RUSTC" -vV
"$BLOOD" --version
(cd code/ledger && "$BLOOD" test && "$BLOOD" check && "$BLOOD" lint && "$BLOOD" build --release --opt 3 -o ../../work/blood)
for key in rust_yes_yes rust_no_no slice_sink no_sink no_input array slice; do
  src=work/$key.rs
  flag=yes
  case "$key" in
    rust_yes_yes) src=code/reference.rs;;
    rust_no_no) src=code/reference.rs; flag=no;;
  esac
  "$RUSTC" --edition=2024 --crate-name m3_job -C opt-level=3 -C overflow-checks=$flag -C debug-assertions=$flag "$src" -o "work/$key"
done
