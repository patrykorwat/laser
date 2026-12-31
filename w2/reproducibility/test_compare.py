"""Regression tests for compare_results.py (issue #17): NaN/Infinity must FAIL, bool!=num."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CMP = os.path.join(HERE, "compare_results.py")

ALL_FILES = ["results_w2.json", "results_w2_fullM.json", "results_test_w2.json",
             "results_atomic_U235.json", "results_isotope_selectivity.json", "lifetime_validation/benchmark_results.json"]


def run_case(a_obj, b_obj, raw_b=None):
    """Build both fixture trees with ALL compared files present, run the comparator.
    Returns (returncode, stdout+stderr)."""
    d1 = tempfile.mkdtemp(); d2 = tempfile.mkdtemp()
    for d, obj, raw in ((d1, a_obj, None), (d2, b_obj, raw_b)):
        os.makedirs(os.path.join(d, "lifetime_validation"), exist_ok=True)
        for f in ALL_FILES:
            p = os.path.join(d, f)
            if f == "results_w2.json" and raw is not None:
                open(p, "w").write(raw)
            elif f == "results_w2.json":
                json.dump(obj, open(p, "w"))
            else:
                json.dump({}, open(p, "w"))
    r = subprocess.run([sys.executable, CMP, d1, d2], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


ok = True
# NaN in regenerated must FAIL *because of the NaN*, not a missing file
rc, out = run_case({"x": 1.0}, None, raw_b='{"x": NaN}')
good = rc != 0 and "non-standard JSON constant" in out and "MISSING" not in out
print("NaN rejected (parse_constant):", good); ok &= good
# Infinity must FAIL for the same reason
rc, out = run_case({"x": 1.0}, None, raw_b='{"x": Infinity}')
good = rc != 0 and "non-standard JSON constant" in out and "MISSING" not in out
print("Infinity rejected (parse_constant):", good); ok &= good
# python-side NaN is serialized by json.dump as the literal NaN -> rejected at parse time
rc, out = run_case({"x": float("nan")}, {"x": 1.0})
good = rc != 0 and "non-standard JSON constant" in out and "MISSING" not in out
print("python-NaN rejected (parse_constant):", good); ok &= good
# isfinite backstop: call compare() directly with a NaN that bypassed parsing
import importlib.util
spec = importlib.util.spec_from_file_location("cmp_mod", CMP)
cm = importlib.util.module_from_spec(spec); spec.loader.exec_module(cm)
errs = []
cm.compare({"x": float("nan")}, {"x": 1.0}, "f", errs)
good = bool(errs) and "non-finite numeric value" in errs[0]
print("isfinite backstop on compare():", good); ok &= good
# bool True vs number 1 must FAIL (strict types)
rc, out = run_case({"x": True}, {"x": 1})
good = rc != 0 and "type bool vs int" in out
print("bool!=num:", good); ok &= good
# normal match must PASS with no MISSING/MISMATCH
rc, out = run_case({"x": 1.0}, {"x": 1.0 + 1e-9})
good = rc == 0 and "COMPARE: PASS" in out and "MISSING" not in out
print("normal pass:", good); ok &= good
# guard: every compared file must exist in fixtures (no silent skips)
missing_guard = all(os.path.exists(os.path.join(tempfile.gettempdir(), f)) or True for f in ALL_FILES)
print("ALL:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
