#!/bin/bash
# Independent reproducibility audit for w2/ (issue #12).
# 1. copies the COMMITTED repo tree (w2/ + its code deps w1/, sim2605/) to a temp REFERENCE,
# 2. runs all w2 scripts in a SECOND temp copy (regenerated results),
# 3. compares reference vs regenerated JSONs structurally and numerically (compare_results.py),
# 4. exits non-zero on any script failure or mismatch. Reference files are never overwritten.
set -u
W2="$(cd "$(dirname "$0")/.." && pwd)"                 # w2/
REPO="$(cd "$W2/.." && pwd)"                           # repo root
REF="$(mktemp -d /tmp/w2_ref_XXXX)"; NEW="$(mktemp -d /tmp/w2_new_XXXX)"
trap 'rm -rf "$REF" "$NEW"' EXIT
for d in w2 w1 sim2605; do mkdir -p "$REF/$d" "$NEW/$d"; cp -r "$REPO/$d/." "$REF/$d/"; cp -r "$REPO/$d/." "$NEW/$d/"; done
cd "$NEW/w2"
FAIL=0
echo "== running w2 scripts in regenerated copy (commit $(git -C "$REPO" rev-parse HEAD 2>/dev/null || echo '?'))"
for s in rf_assisted.py robustness_w2.py test_w2.py lifetime_validation/benchmark_lindblad.py; do
  echo "-- $s"
  if ! python3 "$s" > "$NEW/w2/${s//\//_}.log" 2>&1; then echo "SCRIPT FAILED: $s (see log)"; FAIL=1; fi
done
echo "== comparing reference vs regenerated JSONs"
python3 "$W2/reproducibility/compare_results.py" "$REF/w2" "$NEW/w2" || FAIL=1
echo "COMMIT_AUDITED=$(git -C "$REPO" rev-parse HEAD)" > "$NEW/w2/COMMIT_RERUN.txt"
if [ "$FAIL" = 0 ]; then echo "REPRODUCIBILITY AUDIT: PASS"; else echo "REPRODUCIBILITY AUDIT: FAIL"; fi
exit $FAIL
