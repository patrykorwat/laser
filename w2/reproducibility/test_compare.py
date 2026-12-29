"""Regression tests for compare_results.py (issue #17): NaN/Infinity must FAIL, bool!=num."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
CMP = os.path.join(HERE, "compare_results.py")

def run_case(a_obj, b_obj, raw_b=None):
    d1 = tempfile.mkdtemp(); d2 = tempfile.mkdtemp()
    for d, obj, raw in ((d1, a_obj, None), (d2, b_obj, raw_b)):
        os.makedirs(os.path.join(d, "lifetime_validation"), exist_ok=True)
        p = os.path.join(d, "results_w2.json")
        if raw is not None:
            open(p, "w").write(raw)
        else:
            json.dump(obj, open(p, "w"))
        for f in ["results_w2_fullM.json", "results_test_w2.json"]:
            json.dump({}, open(os.path.join(d, f), "w"))
        json.dump({}, open(os.path.join(d, "lifetime_validation/benchmark_results.json"), "w"))
    r = subprocess.run([sys.executable, CMP, d1, d2], capture_output=True, text=True)
    return r.returncode

ok = True
# NaN in regenerated must FAIL
rc = run_case({"x": 1.0}, None, raw_b='{"x": NaN}')
print("NaN rejected:", rc != 0); ok &= rc != 0
# Infinity must FAIL
rc = run_case({"x": 1.0}, None, raw_b='{"x": Infinity}')
print("Infinity rejected:", rc != 0); ok &= rc != 0
# bool True vs number 1 must FAIL (strict types)
rc = run_case({"x": True}, {"x": 1})
print("bool!=num:", rc != 0); ok &= rc != 0
# normal match must PASS
rc = run_case({"x": 1.0}, {"x": 1.0 + 1e-9})
print("normal pass:", rc == 0); ok &= rc == 0
# non-finite via float in object must FAIL
rc = run_case({"x": float("nan")}, {"x": 1.0})
print("python-NaN rejected:", rc != 0); ok &= rc != 0
print("ALL:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
