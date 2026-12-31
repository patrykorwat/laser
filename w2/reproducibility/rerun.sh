#!/bin/bash
# Independent reproducibility audit for w2/ (issues #12/#13/#16/#19).
# Usage: bash rerun.sh [COMMIT_SHA]   (default: HEAD)
# Fail-fast: set -euo pipefail. Any failure aborts with non-zero exit.
# 1. warns if the worktree is dirty (audit still uses the immutable SHA snapshot),
# 2. exports the EXACT commit twice via `git archive` (REF = reference, NEW = run copy),
# 3. validates environment against the requirements.txt FROM THE AUDITED SNAPSHOT ($REF),
#    incl. interpreter version,
# 4. runs all w2 scripts in NEW,
# 5. compares REF vs NEW JSONs with compare_results.py (strict types, no NaN/Inf,
#    explicit tolerance schema),
# 6. writes a machine-readable audit manifest (SHA256 of all JSONs, per-script status).
set -euo pipefail
W2="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$(cd "$W2/.." && pwd)"
SHA="$(git -C "$REPO" rev-parse "${1:-HEAD}")"
if [ -n "$(git -C "$REPO" status --porcelain)" ]; then
  echo "WORKTREE DIRTY — auditing committed snapshot $SHA only (uncommitted changes excluded)"
fi
REF="$(mktemp -d /tmp/w2_ref_XXXX)"; NEW="$(mktemp -d /tmp/w2_new_XXXX)"
trap 'rm -rf "$REF" "$NEW"' EXIT
git -C "$REPO" archive "$SHA" | tar -x -C "$REF"
git -C "$REPO" archive "$SHA" | tar -x -C "$NEW"

echo "== environment (from audited snapshot $SHA)"
PY_VER="$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])')"
PY_WANT="$(grep -E '^# Python' "$REF/w2/reproducibility/requirements.txt" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)"
echo "python3 $PY_VER (snapshot expects $PY_WANT)"
if [ -n "$PY_WANT" ] && [ "$PY_VER" != "$PY_WANT" ]; then
  echo "ENV MISMATCH: python $PY_VER != $PY_WANT"; exit 1
fi
REQTXT="$REF/w2/reproducibility/requirements.txt"
# #21: the audited snapshot MUST declare the complete pin set; missing entry = FAIL
for pkg in numpy scipy; do
  grep -qE "^${pkg}==[0-9]" "$REQTXT" || { echo "PIN MISSING in audited snapshot: $pkg"; exit 1; }
done
PINS=()
while IFS= read -r pin; do PINS+=("$pin"); done < <(grep -E '^(numpy|scipy)==' "$REQTXT" || true)
[ "${#PINS[@]}" -eq 2 ] || { echo "INCOMPLETE pin set (${#PINS[@]} entries)"; exit 1; }
for pin in "${PINS[@]}"; do
  pkg="${pin%%==*}"; want="${pin#*==}"
  have="$(python3 -c "import $pkg; print($pkg.__version__)")"
  if [ "$have" != "$want" ]; then echo "ENV MISMATCH: $pkg have $have want $want"; exit 1; fi
  echo "OK $pkg==$want"
done

cd "$NEW/w2"
SCRIPTS="rf_assisted.py robustness_w2.py test_w2.py lifetime_validation/benchmark_lindblad.py atomic_u235.py reproducibility/test_compare.py reproducibility/validate_ledger.py reproducibility/test_validate_ledger.py reproducibility/check_results_consistency.py"
STATUSFILE="$NEW/w2/reproducibility/script_status.txt"; : > "$STATUSFILE"
FAIL=0
for s in $SCRIPTS; do
  echo "-- $s"
  if python3 "$s" > "$NEW/w2/${s//\//_}.log" 2>&1; then echo "$s ok" >> "$STATUSFILE"; else echo "$s FAILED" >> "$STATUSFILE"; echo "SCRIPT FAILED: $s"; FAIL=1; fi
done

echo "== comparing reference vs regenerated JSONs"
if ! python3 "$REF/w2/reproducibility/compare_results.py" "$REF/w2" "$NEW/w2"; then FAIL=1; fi

echo "== writing audit manifest"
python3 - "$SHA" "$PY_VER" "$FAIL" "$REF" "$NEW" <<'PYEOF'
import json, sys, hashlib, platform, datetime
sha, pyver, fail, ref, new = sys.argv[1:6]
def sha256(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
files = ["results_w2.json", "results_w2_fullM.json", "results_test_w2.json",
         "lifetime_validation/benchmark_results.json", "results_atomic_U235.json"]
scripts = {}
for line in open(f"{new}/w2/reproducibility/script_status.txt"):
    s, st = line.split()
    scripts[s] = st
man = {
    "commit_audited": sha,
    "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "python": pyver,
    "platform": platform.platform(),
    "packages": {p: __import__(p).__version__ for p in ("numpy", "scipy")},
    "scripts": scripts,
    "json_sha256": {f: {"reference": sha256(f"{ref}/w2/{f}"),
                        "regenerated": sha256(f"{new}/w2/{f}"),
                        "bit_identical": sha256(f"{ref}/w2/{f}") == sha256(f"{new}/w2/{f}")}
                   for f in files},
    # bit_identical = SHA256 equal (byte-for-byte); otherwise the comparator has already
    # verified numeric equivalence within OBSERVABLE_TOLERANCES -> "within_tolerance".
    "reproducibility_scope": {
        "bit_identical_files": [f for f in files if sha256(f"{ref}/w2/{f}") == sha256(f"{new}/w2/{f}")],
        "within_tolerance_files": [f for f in files if sha256(f"{ref}/w2/{f}") != sha256(f"{new}/w2/{f}")],
        "note": "bit_identical and within_tolerance are DIFFERENT claims; do not report them as the same kind of reproducibility",
    },
    "audit_result": "FAIL" if fail == "1" else "PASS",
}
out = f"{new}/w2/reproducibility/last_audit_manifest.json"
json.dump(man, open(out, "w"), indent=1)
print("manifest written:", man["audit_result"])
PYEOF
cp "$NEW/w2/reproducibility/last_audit_manifest.json" "$REPO/w2/reproducibility/last_audit_manifest.json"

if [ "$FAIL" = 0 ]; then echo "REPRODUCIBILITY AUDIT: PASS (commit $SHA)"; else echo "REPRODUCIBILITY AUDIT: FAIL"; exit 1; fi
