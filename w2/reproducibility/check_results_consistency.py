#!/usr/bin/env python3
"""Artifact consistency checks over COMMITTED result JSONs (reviewer: extend emission
consistency to ALL stored cases, with JSON rounding tolerance).

Checks, for every stored decay case in results_atomic_U235.json and
results_w2_fullM.json::decay_all_segments:
  - required fields present (n_emit_total / n_emit_optical / n_emit_RF where applicable)
  - n_emit_optical >= -RTOL_ROUND, n_emit_RF >= -RTOL_ROUND, n_emit_total >= -RTOL_ROUND
  - |n_emit_total - (n_emit_optical + n_emit_RF)| <= RTOL_ROUND
RTOL_ROUND = 2e-5 covers the 5-6 decimal rounding used when writing the JSONs.
Exit 1 on any violation. Runs in the reproducibility audit (rerun.sh).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
W2 = os.path.join(HERE, "..")
RTOL_ROUND = 2e-5

errs = []
checked = 0


def check_decay_case(tag, d):
    global checked
    checked += 1
    for k in ("n_emit_total", "n_emit_optical", "n_emit_RF"):
        if k not in d:
            errs.append(f"{tag}: missing field {k}")
            return
        v = d[k]
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            errs.append(f"{tag}: {k} not numeric: {v!r}")
            return
        if v < -RTOL_ROUND:
            errs.append(f"{tag}: {k} = {v} < -{RTOL_ROUND} (negative emission)")
    if all(k in d for k in ("n_emit_total", "n_emit_optical", "n_emit_RF")):
        bal = abs(d["n_emit_total"] - (d["n_emit_optical"] + d["n_emit_RF"]))
        if bal > RTOL_ROUND:
            errs.append(f"{tag}: emission balance off by {bal:.2e} (> {RTOL_ROUND})")


au = json.load(open(os.path.join(W2, "results_atomic_U235.json")))
iso = json.load(open(os.path.join(W2, "results_isotope_selectivity.json")))
for k, v in au.items():
    if isinstance(v, dict) and "n_emit_total" in v:
        check_decay_case(f"results_atomic_U235.json::{k}", v)

for k, v in iso.items():
    if isinstance(v, dict) and "n_emit_total" in v:
        check_decay_case(f"results_isotope_selectivity.json::{k}", v)

fm = json.load(open(os.path.join(W2, "results_w2_fullM.json")))
for tag, d in (fm.get("decay_all_segments") or {}).items():
    for tau, seg in d.items():
        if isinstance(seg, dict) and "full" in seg:
            check_decay_case(f"results_w2_fullM.json::decay_all_segments::{tag}::{tau}::full", seg["full"])

if errs:
    print(f"RESULTS CONSISTENCY: FAIL ({len(errs)} problems in {checked} cases)")
    for e in errs:
        print("  -", e)
    sys.exit(1)
print(f"RESULTS CONSISTENCY: PASS ({checked} decay cases: non-negativity + emission balance within JSON rounding)")
