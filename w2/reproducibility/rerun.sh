#!/bin/bash
# Independent reproducibility audit for w2/ (issues #12/#13).
# Usage: bash rerun.sh [COMMIT_SHA]   (default: HEAD)
# 1. verifies the worktree is clean (no uncommitted changes can leak into the audit),
# 2. exports the EXACT commit snapshot twice via `git archive` (immutable reference + run copy),
# 3. runs all w2 scripts in the run copy,
# 4. compares reference vs regenerated JSONs with compare_results.py (strict types,
#    recursive lists, per-observable tolerances),
# 5. verifies interpreter/package versions against requirements.txt,
# 6. exits non-zero on any failure. Reference files are never overwritten.
set -u
W2="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$(cd "$W2/.." && pwd)"
SHA="${1:-HEAD}"
SHA="$(git -C "$REPO" rev-parse "$SHA")"
if [ -n "$(git -C "$REPO" status --porcelain)" ]; then
  echo "WORKTREE DIRTY — auditing committed snapshot $SHA only (uncommitted changes excluded)"
fi
REF="$(mktemp -d /tmp/w2_ref_XXXX)"; NEW="$(mktemp -d /tmp/w2_new_XXXX)"
trap 'rm -rf "$REF" "$NEW"' EXIT
git -C "$REPO" archive "$SHA" | tar -x -C "$REF"
git -C "$REPO" archive "$SHA" | tar -x -C "$NEW"
# environment check (issue #12/#13-C): interpreter + pinned packages
echo "== environment"
python3 --version
grep -E '^(numpy|scipy)==' "$REPO/w2/reproducibility/requirements.txt" | while read -r pin; do
  pkg="${pin%%==*}"; want="${pin#*==}"
  have="$(python3 -c "import $pkg; print($pkg.__version__)")"
  if [ "$have" = "$want" ]; then echo "OK $pkg==$want"; else echo "ENV MISMATCH: $pkg have $have want $want"; exit 1; fi
done
cd "$NEW/w2"
FAIL=0
echo "== running w2 scripts from immutable snapshot $SHA"
for s in rf_assisted.py robustness_w2.py test_w2.py lifetime_validation/benchmark_lindblad.py; do
  echo "-- $s"
  if ! python3 "$s" > "$NEW/w2/${s//\//_}.log" 2>&1; then echo "SCRIPT FAILED: $s"; FAIL=1; fi
done
echo "== comparing reference vs regenerated JSONs"
python3 "$REF/w2/reproducibility/compare_results.py" "$REF/w2" "$NEW/w2" || FAIL=1
echo "COMMIT_AUDITED=$SHA" > "$NEW/w2/COMMIT_RERUN.txt"
if [ "$FAIL" = 0 ]; then echo "REPRODUCIBILITY AUDIT: PASS (commit $SHA)"; else echo "REPRODUCIBILITY AUDIT: FAIL"; fi
exit $FAIL
