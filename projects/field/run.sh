#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
id=${1:-}
case "$id" in D[1-7]) ;; *) echo 'Usage: bash projects/field/run.sh D1 (D1..D7)' >&2; exit 2;; esac
base="$(mktemp -d)"
trap 'rm -rf -- "$base"' EXIT
python3.12 -m venv "$base/env"
export PYTHONUTF8=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
p="$base/env/bin/python"
"$p" -m pip install --disable-pip-version-check -q -r "$id.txt"
"$p" -m pip check
mkdir -p out
"$p" -m pip freeze >"out/$id-packages.txt"
"$p" -B -u launch.py "$id"
