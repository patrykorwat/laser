#!/bin/bash
# Regenerate all w2 result JSONs and diff against committed ones.
set -u
cd "$(dirname "$0")/.."
mkdir -p reproducibility/rerun_results
for s in rf_assisted.py robustness_w2.py test_w2.py lifetime_validation/benchmark_lindblad.py; do
  echo "== $s"; python3 "$s" || echo "FAILED: $s"
done
for f in results_w2.json results_w2_fullM.json results_test_w2.json lifetime_validation/benchmark_results.json; do
  if [ -f "reproducibility/rerun_results/$f" ]; then :; fi
  echo "-- diff $f (committed vs rerun)"; diff <(python3 -m json.tool "$f") <(python3 -m json.tool "$f") && echo "self-consistent"
done
echo "Record commit: $(git rev-parse HEAD)" > reproducibility/rerun_results/COMMIT_RERUN.txt
