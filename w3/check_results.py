#!/usr/bin/env python3
"""Read-only structural validator for w3/results_w3.json (issue #36).

Checks JSON syntax (rejecting NaN/Infinity), required keys, field types, record
completeness, finiteness, and internal consistency (ng=2Jg+1, nm=2Jm+1,
S_ss = Pm_I0 / max(Pm_Ipos, 1e-12)). Never imports or executes cpt_steady.py and
never modifies the file. Works without ATX or a solver.

Usage: python3 w3/check_results.py [path]   (default: w3/results_w3.json next to this file)
Exit 0 = valid, 1 = violations (each printed with record and field names).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "results_w3.json")

TOP_KEY = "W3_cpt_steady"
RECORD_FIELDS = {                      # name -> (type check, extra predicate)
    "Jg": (int, lambda v: v >= 0),
    "Jm": (int, lambda v: v >= 0),
    "I": ((int, float), lambda v: v >= 0),
    "ng": (int, lambda v: v > 0),
    "nm": (int, lambda v: v > 0),
    "Pm_I0": ((int, float), lambda v: 0.0 <= v <= 1.0),
    "Pm_Ipos": ((int, float), lambda v: 0.0 <= v <= 1.0),
    "S_ss": ((int, float), lambda v: v > 0),
}


def _reject_constant(x):
    raise ValueError(f"non-finite JSON constant: {x}")


def load_results(path):
    """Load JSON strictly (NaN/Infinity rejected). Returns (obj, errors)."""
    try:
        with open(path) as f:
            text = f.read()
    except OSError as e:
        return None, [f"cannot read {path}: {e}"]
    try:
        obj = json.loads(text, parse_constant=_reject_constant)
    except (ValueError, json.JSONDecodeError) as e:
        return None, [f"malformed JSON in {path}: {e}"]
    return obj, []


def validate_results(obj):
    """Return list of error strings (empty = valid). Pure; does not touch the file."""
    errs = []
    if not isinstance(obj, dict):
        return [f"top level must be an object, got {type(obj).__name__}"]
    if TOP_KEY not in obj:
        errs.append(f"missing top-level key '{TOP_KEY}'")
        return errs
    rows = obj[TOP_KEY]
    if not isinstance(rows, list) or not rows:
        return [f"'{TOP_KEY}' must be a non-empty list"]
    for idx, rec in enumerate(rows):
        tag = f"{TOP_KEY}[{idx}]"
        if not isinstance(rec, dict):
            errs.append(f"{tag}: record must be an object")
            continue
        for field, (types, pred) in RECORD_FIELDS.items():
            if field not in rec:
                errs.append(f"{tag}: missing field '{field}'")
                continue
            v = rec[field]
            if isinstance(v, bool) or not isinstance(v, types):
                errs.append(f"{tag}: field '{field}' has invalid type {type(v).__name__} (value {v!r})")
                continue
            if isinstance(v, float) and not math.isfinite(v):
                errs.append(f"{tag}: field '{field}' is not finite ({v})")
                continue
            if not pred(v):
                errs.append(f"{tag}: field '{field}' violates range constraint (value {v!r})")
        # internal consistency with the model definitions used to produce the file:
        # sim2605 System uses F_range(J,I), so ng = 2*min(Jg,I)+1 and nm = 2*min(Jm,I)+1
        if all(f in rec for f in ("Jg", "Jm", "I", "ng", "nm")) and \
           all(isinstance(rec[f], (int, float)) and not isinstance(rec[f], bool) for f in ("Jg", "Jm", "I", "ng", "nm")):
            if rec["ng"] != 2 * min(rec["Jg"], rec["I"]) + 1:
                errs.append(f"{tag}: ng={rec['ng']} != 2*min(Jg,I)+1={2*min(rec['Jg'], rec['I'])+1}")
            if rec["nm"] != 2 * min(rec["Jm"], rec["I"]) + 1:
                errs.append(f"{tag}: nm={rec['nm']} != 2*min(Jm,I)+1={2*min(rec['Jm'], rec['I'])+1}")
        if all(f in rec for f in ("Pm_I0", "Pm_Ipos", "S_ss")) and \
           all(isinstance(rec[f], (int, float)) and not isinstance(rec[f], bool) for f in ("Pm_I0", "Pm_Ipos", "S_ss")):
            s_expected = rec["Pm_I0"] / max(rec["Pm_Ipos"], 1e-12)
            if not math.isclose(rec["S_ss"], s_expected, rel_tol=1e-3, abs_tol=1e-12):
                errs.append(f"{tag}: S_ss={rec['S_ss']} inconsistent with Pm_I0/max(Pm_Ipos,1e-12)={s_expected:.6g}")
    return errs


def validate_file(path):
    obj, errs = load_results(path)
    if obj is None:
        return errs
    return errs + validate_results(obj)


def main(argv):
    path = argv[1] if len(argv) > 1 else DEFAULT
    errs = validate_file(path)
    if errs:
        print(f"W3 RESULTS VALIDATION: FAIL ({len(errs)} problems in {path})")
        for e in errs:
            print("  -", e)
        return 1
    print(f"W3 RESULTS VALIDATION: PASS ({path})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
