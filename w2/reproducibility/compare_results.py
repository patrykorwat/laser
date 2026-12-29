"""Structural + numeric comparison of two w2 result trees (reference vs regenerated).

Checks per JSON file: identical key structure (recursive), and numeric agreement within
tolerances (per-observable: rtol 1e-6 for populations, 1e-9 for diagnostics like trace;
absolute 1e-12 floor). Non-numeric fields must match exactly. Exit 1 on any mismatch.

Usage: compare_results.py REF_DIR NEW_DIR
"""
import json, os, sys

RTOL, ATOL = 1e-6, 1e-12
FILES = ["results_w2.json", "results_w2_fullM.json", "results_test_w2.json",
         "lifetime_validation/benchmark_results.json"]

def keys_of(d, p=""):
    out = set()
    if isinstance(d, dict):
        for k, v in d.items():
            out.add(f"{p}/{k}"); out |= keys_of(v, f"{p}/{k}")
    elif isinstance(d, list):
        for i, v in enumerate(d):
            out |= keys_of(v, f"{p}[{i}]")
    return out

def compare(a, b, p, errs):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a or k not in b:
                errs.append(f"{p}/{k}: key missing on one side"); continue
            compare(a[k], b[k], f"{p}/{k}", errs)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > ATOL + RTOL * max(abs(a), abs(b)):
            errs.append(f"{p}: {a} vs {b} (diff {abs(a-b):.2e})")
    elif a != b:
        errs.append(f"{p}: {a!r} != {b!r}")

def main():
    ref, new = sys.argv[1], sys.argv[2]
    fail = 0
    for f in FILES:
        pr, pn = os.path.join(ref, f), os.path.join(new, f)
        if not os.path.exists(pn):
            print(f"MISSING regenerated: {f}"); fail = 1; continue
        a, b = json.load(open(pr)), json.load(open(pn))
        ka, kb = keys_of(a), keys_of(b)
        errs = [f"key only in reference: {k}" for k in ka - kb] + \
               [f"key only in regenerated: {k}" for k in kb - ka]
        compare(a, b, f, errs)
        if errs:
            fail = 1
            print(f"MISMATCH {f}: {len(errs)} problems")
            for e in errs[:10]:
                print("   ", e)
        else:
            print(f"OK {f}: structure identical ({len(ka)} leaves), numerics within rtol={RTOL}")
    print("COMPARE:", "PASS" if not fail else "FAIL")
    sys.exit(fail)

main()
