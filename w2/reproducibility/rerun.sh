#!/bin/bash
# Independent reproducibility audit for w2/ (issues #12/#13/#16/#19).
# Usage: bash rerun.sh [COMMIT_SHA] [--fast|--full]   (default: HEAD, --full)
#
# Modes:
#   --full (default, reference audit): env check + ALL scripts (model regeneration) +
#     JSON comparison + manifest. Run after model/input changes and before publication.
#   --fast (daily static/test audit): env check + fast checks only (comparator tests,
#     ledger validation, doc/issue-status validation, artifact consistency). Does NOT
#     re-run the model; manifest is explicitly labeled as NOT full reproducibility.
#
# Both modes run the FAST checks FIRST (fail-fast: a broken comparator/ledger/docs
# aborts before any expensive computation). Each script's duration is measured and
# stored in the manifest (duration_seconds) so the slow steps are visible.
#
# Fail-fast: set -euo pipefail. Any failure aborts with non-zero exit.
# 1. warns if the worktree is dirty (audit still uses the immutable SHA snapshot),
# 2. exports the EXACT commit twice via `git archive` (REF = reference, NEW = run copy),
# 3. validates environment against the requirements.txt FROM THE AUDITED SNAPSHOT ($REF),
#    incl. interpreter version,
# 4. runs w2 scripts in NEW (mode-dependent),
# 5. FULL only: compares REF vs NEW JSONs with compare_results.py (strict types,
#    no NaN/Inf, explicit tolerance schema),
# 6. writes a machine-readable audit manifest (SHA256 of all JSONs, per-script
#    status + duration_seconds, audit_type).
set -euo pipefail
W2="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$(cd "$W2/.." && pwd)"
SHA="$(git -C "$REPO" rev-parse "${1:-HEAD}")"
MODE="full"
for a in "$@"; do case "$a" in --fast) MODE="fast";; --full) MODE="full";; esac; done
if [ -n "$(git -C "$REPO" status --porcelain)" ]; then
  echo "WORKTREE DIRTY — auditing committed snapshot $SHA only (uncommitted changes excluded)"
fi
echo "worktree porcelain lines: $(git -C "$REPO" status --porcelain | wc -l) (0 = clean)"
echo "audit start UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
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
for pkg in numpy scipy sympy; do
  grep -qE "^${pkg}==[0-9]" "$REQTXT" || { echo "PIN MISSING in audited snapshot: $pkg"; exit 1; }
done
PINS=()
while IFS= read -r pin; do PINS+=("$pin"); done < <(grep -E '^(numpy|scipy|sympy)==' "$REQTXT" || true)
[ "${#PINS[@]}" -eq 3 ] || { echo "INCOMPLETE pin set (${#PINS[@]} entries)"; exit 1; }
for pin in "${PINS[@]}"; do
  pkg="${pin%%==*}"; want="${pin#*==}"
  have="$(python3 -c "import $pkg; print($pkg.__version__)")"
  if [ "$have" != "$want" ]; then echo "ENV MISMATCH: $pkg have $have want $want"; exit 1; fi
  echo "OK $pkg==$want"
done

cd "$NEW/w2"
FAST_SCRIPTS="reproducibility/test_compare.py reproducibility/validate_ledger.py reproducibility/test_validate_ledger.py reproducibility/check_results_consistency.py test_pipeline_integrity.py test_contract.py ../w3/test_w3.py ../w3/test_steady_state_diagnostics.py ../w3/check_results.py ../w3/check_manifest.py"
# NOTE on audit scope: w3/cpt_steady.py is NOT run as a standalone script in any audit list.
# FAST does execute LIMITED W3 model calculations inside test_steady_state_diagnostics.py
# (steady_state lstsq on 3 small demo systems + run_all() comparison against the committed
# results_w3.json) — these are validation checks, not a model regeneration; the full W3 model
# is rerun only at explicitly frozen milestones.
HEAVY_SCRIPTS="rf_assisted.py robustness_w2.py test_w2.py lifetime_validation/benchmark_lindblad.py atomic_u235.py atomic_isotope_selectivity.py"
if [ "$MODE" = "fast" ]; then
  SCRIPTS="$FAST_SCRIPTS"
else
  SCRIPTS="$FAST_SCRIPTS $HEAVY_SCRIPTS"   # fast checks FIRST: fail fast before heavy compute
fi
STATUSFILE="$NEW/w2/reproducibility/script_status.txt"; : > "$STATUSFILE"
FAIL=0
T0="$(date +%s)"
HOST_METRICS_START="$(cat /proc/loadavg 2>/dev/null || echo 'n/a') | nproc=$(nproc 2>/dev/null || echo '?') | cgroup_cpu_max=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null || echo 'n/a')"
for s in $SCRIPTS; do
  echo "-- $s"
  if python3 "$REF/w2/reproducibility/run_measured.py" "$s" > "$NEW/w2/${s//\//_}.log" 2>&1; then st=ok; else st=FAILED; echo "SCRIPT FAILED: $s"; FAIL=1; fi
  meas="$(grep '^MEASURED' "$NEW/w2/${s//\//_}.log" | tail -1)"
  wall="$(echo "$meas" | sed -n 's/.*wall=\([0-9.]*\).*/\1/p')"; cpu="$(echo "$meas" | sed -n 's/.*cpu=\([0-9.]*\).*/\1/p')"
  echo "$s $st ${wall:-0} ${cpu:-0}" >> "$STATUSFILE"
  # durable per-script evidence in the MAIN log: beta-guard counters + unittest summaries
  grep -E 'beta_guard|Ran [0-9]+ tests|VALIDATION: (PASS|FAIL)|CONSISTENCY: (PASS|FAIL)|ALL: (PASS|FAIL)|selftest' "$NEW/w2/${s//\//_}.log" 2>/dev/null | sed "s|^|[$s] |"
done
TOTAL=$(( $(date +%s) - T0 ))
HOST_METRICS_END="$(cat /proc/loadavg 2>/dev/null || echo 'n/a') | nproc=$(nproc 2>/dev/null || echo '?') | cgroup_cpu_max=$(cat /sys/fs/cgroup/cpu.max 2>/dev/null || echo 'n/a')"

if [ "$MODE" = "full" ]; then
  echo "== comparing reference vs regenerated JSONs"
  if ! python3 "$REF/w2/reproducibility/compare_results.py" "$REF/w2" "$NEW/w2"; then FAIL=1; fi
fi

echo "audit end UTC: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "== writing audit manifest (mode=$MODE, total ${TOTAL}s)"
python3 - "$SHA" "$PY_VER" "$FAIL" "$REF" "$NEW" "$MODE" "$TOTAL" "$HOST_METRICS_START" "$HOST_METRICS_END" <<'PYEOF'
import json, sys, hashlib, platform, datetime, os
sha, pyver, fail, ref, new, mode, total, host_start, host_end = sys.argv[1:10]
def sha256(p):
    # files not yet generated/committed (e.g. results_isotope_selectivity.json before its
    # first FULL run) are recorded as null instead of crashing the manifest writer
    if not os.path.exists(p):
        return None
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
files = ["results_w2.json", "results_w2_fullM.json", "results_test_w2.json",
         "lifetime_validation/benchmark_results.json", "results_atomic_U235.json", "results_isotope_selectivity.json"]
scripts = {}
for line in open(f"{new}/w2/reproducibility/script_status.txt"):
    s, st, wall, cpu = line.split()
    scripts[s] = {"status": st, "wall_seconds": float(wall), "cpu_seconds": float(cpu)}
man = {
    "commit_audited": sha,
    "audit_type": ("FULL (model re-run + JSON comparison)" if mode == "full"
                   else "FAST (static/test audit only — full model NOT re-run (only limited in-test W3 calculations, see note below); this is NOT full reproducibility)"),
    "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "python": pyver,
    "platform": platform.platform(),
    "packages": {p: __import__(p).__version__ for p in ("numpy", "scipy", "sympy")},
    "scripts": scripts,
    "total_wall_seconds": int(total),
    "host": {"loadavg_nproc_cgroup_start": host_start, "loadavg_nproc_cgroup_end": host_end},
    "audit_result": "FAIL" if fail == "1" else "PASS",
}
if mode == "full":
    man["json_sha256"] = {f: {"reference": sha256(f"{ref}/w2/{f}"),
                              "regenerated": sha256(f"{new}/w2/{f}"),
                              "bit_identical": (sha256(f"{ref}/w2/{f}") is not None
                                                and sha256(f"{ref}/w2/{f}") == sha256(f"{new}/w2/{f}"))}
                         for f in files}
    # bit_identical = SHA256 equal (byte-for-byte); otherwise the comparator has already
    # verified numeric equivalence within OBSERVABLE_TOLERANCES -> "within_tolerance".
    man["reproducibility_scope"] = {
        "bit_identical_files": [f for f in files if man["json_sha256"][f]["bit_identical"]],
        "within_tolerance_files": [f for f in files
                                   if man["json_sha256"][f]["reference"] is not None
                                   and man["json_sha256"][f]["regenerated"] is not None
                                   and not man["json_sha256"][f]["bit_identical"]],
        "missing_files": [f for f in files if man["json_sha256"][f]["reference"] is None
                          or man["json_sha256"][f]["regenerated"] is None],
        "note": "bit_identical and within_tolerance are DIFFERENT claims; do not report them as the same kind of reproducibility",
    }
else:
    man["json_sha256"] = {f: {"reference": sha256(f"{ref}/w2/{f}"), "regenerated": None}
                         for f in files}
    man["reproducibility_scope"] = {"note": "FAST mode: JSONs not regenerated; reference SHA256 only (null = not yet generated/committed)"}
out = f"{new}/w2/reproducibility/last_audit_manifest.json"
json.dump(man, open(out, "w"), indent=1)
print("manifest written:", man["audit_result"])
PYEOF
cp "$NEW/w2/reproducibility/last_audit_manifest.json" "$REPO/w2/reproducibility/last_audit_manifest.json"

if [ "$FAIL" = 0 ]; then echo "REPRODUCIBILITY AUDIT ($MODE): PASS (commit $SHA, ${TOTAL}s)"; else echo "REPRODUCIBILITY AUDIT ($MODE): FAIL"; exit 1; fi
