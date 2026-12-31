"""Strict structural + numeric comparison of two w2 result trees (issues #12/#14/#17/#18).

- recursive through dicts AND lists (element-wise, index-checked);
- strict JSON types: bool is never treated as a number (True != 1 here);
- NaN/Infinity rejected at parse time (parse_constant) and via math.isfinite (#17);
- per-observable tolerances from the explicit OBSERVABLE_TOLERANCES schema
  (exact path suffixes; diagnostics atol=1e-9), default rtol=1e-6/atol=1e-12 (#18);
- non-numeric leaves must match exactly.

Usage: compare_results.py REF_DIR NEW_DIR   (exit 0 = PASS)
"""
import json, math, os, sys

# Explicit per-observable tolerance schema (issue #18). Default applies to all
# other numeric leaves (populations, selectivities, xp, areas...).
OBSERVABLE_TOLERANCES = {
    # exact key-path suffix -> (rtol, atol); diagnostics get absolute-only tolerance
    "/max_dpe": (0.0, 1e-9), "/max_dcoh": (0.0, 1e-9), "/max_trace_dev": (0.0, 1e-9),
    "/trace_dev": (0.0, 1e-9), "/herm": (0.0, 1e-9), "/min_eig": (0.0, 1e-9),
    "/abs_dev": (0.0, 1e-9), "/max_drho": (0.0, 1e-9),
    "/loss": (0.0, 1e-9),
}
DEFAULT_TOL = (1e-6, 1e-12)   # (rtol, atol) for physical observables
FILES = ["results_w2.json", "results_w2_fullM.json", "results_test_w2.json", "results_atomic_U235.json", "results_isotope_selectivity.json",
         "lifetime_validation/benchmark_results.json"]


def _reject_const(x):
    raise ValueError(f"non-standard JSON constant: {x}")   # NaN / Infinity / -Infinity


def load_json_strict(path):
    with open(path) as f:
        return json.load(f, parse_constant=_reject_const)


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def tol_for(path):
    for suffix, tol in OBSERVABLE_TOLERANCES.items():
        if path.lower().endswith(suffix):
            return tol
    return DEFAULT_TOL


def compare(a, b, path, errs):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                errs.append(f"{path}/{k}: present on one side only"); continue
            compare(a[k], b[k], f"{path}/{k}", errs)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            errs.append(f"{path}: list length {len(a)} vs {len(b)}"); return
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{path}[{i}]", errs)
    elif is_num(a) and is_num(b):
        if not (math.isfinite(a) and math.isfinite(b)):   # issue #17
            errs.append(f"{path}: non-finite numeric value ({a} vs {b})")
            return
        rtol, atol = tol_for(path)
        if abs(a - b) > atol + rtol * max(abs(a), abs(b)):
            errs.append(f"{path}: {a} vs {b} (diff {abs(a-b):.2e} > tol)")
    elif type(a) is not type(b):
        errs.append(f"{path}: type {type(a).__name__} vs {type(b).__name__}")
    elif a != b:
        errs.append(f"{path}: {a!r} != {b!r}")


def leaves(d, p=""):
    n = 0
    if isinstance(d, dict):
        for k, v in d.items():
            n += leaves(v, f"{p}/{k}")
    elif isinstance(d, list):
        for i, v in enumerate(d):
            n += leaves(v, f"{p}[{i}]")
    else:
        n = 1
    return n


def main():
    ref, new = sys.argv[1], sys.argv[2]
    fail = 0
    for f in FILES:
        pr, pn = os.path.join(ref, f), os.path.join(new, f)
        if not os.path.exists(pn):
            print(f"MISSING regenerated: {f}"); fail = 1; continue
        a, b = load_json_strict(pr), load_json_strict(pn)
        errs = []
        compare(a, b, f, errs)
        if errs:
            fail = 1
            print(f"MISMATCH {f}: {len(errs)} problems")
            for e in errs[:10]:
                print("   ", e)
        else:
            print(f"OK {f}: structure identical ({leaves(a)} leaves), numerics within tolerance")
    print("COMPARE:", "PASS" if not fail else "FAIL")
    sys.exit(fail)


if __name__ == "__main__":
    main()
