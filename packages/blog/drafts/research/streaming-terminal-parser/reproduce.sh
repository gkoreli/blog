#!/usr/bin/env bash
# Keep the checked-in evidence intact. Every run has a separate output folder.
set -euo pipefail
cd "$(dirname "$0")"
repo=$(git rev-parse --show-toplevel)
run=$(mktemp -d)
echo "Experiment directory $run"
mkdir -p "$run"/{results,verus}
cp ./*.py parser.{ts,rs,go} meter.c scan-*.patch read-sizes.json "$run"
cp verus/{check.sh,text.rs,build.py} "$run/verus/"
cd "$run"

python3 capture.py
python3 pairs.py
python3 build.py
python3 check.py > results/checks.json
python3 bench.py
python3 build.py --edits > results/edits.csv
python3 matched.py
bash verus/check.sh
python3 verified.py
python3 clean.py > results/clean.csv
python3 holdout.py "$repo"
python3 lifetime.py
python3 report.py > RESULTS.md
python3 reads.py
python3 schedule.py
python3 read_report.py > READS.md
echo "Results in $run/RESULTS.md"
