# W2 VALIDATION BASELINE (stage 0 — frozen state)

**License:** CC BY 4.0. Frozen at two commits:
- `9c741d5f454547a22c646c16f63017fa6dc5ed0a` — immutable-snapshot audit, strict comparator, full-state convergence;
- `e8dcd2c2b35e66dba13210fcce854acda61da22e` — fail-fast env validation, NaN/Inf rejection, tolerance schema, audit manifest, ROADMAP, this baseline.

## What is frozen

- Code: `rf_assisted.py` (F-only, historical), `robustness_w2.py` (full-M, authoritative),
  `test_w2.py` (15/15 PASS), `lifetime_validation/benchmark_lindblad.py` (3/3 PASS),
  `reproducibility/` (rerun.sh, compare_results.py, test_compare.py, requirements.txt).
- Results: `results_w2.json`, `results_w2_fullM.json`, `results_test_w2.json`,
  `lifetime_validation/benchmark_results.json`, `reproducibility/last_audit_manifest.json`.
- Environment: Python 3.14.4, numpy==2.4.5, scipy==1.16.3 (darwin-arm64).
- Reproducibility audit of the frozen SHA: PASS (see `reproducibility/last_audit_manifest.json`).

## Model-status caveat (issue #43)

All W2 artifacts below are outputs of the **time-independent normalized transverse coupling (I_x) model**
(time-independent RF operator, unit-rms normalized — not a physically calibrated field;
no resonant carrier in code; same in `rf_assisted.py`). Provenance classes describe
*which model produced the numbers*, not physical validation of a resonant RF mechanism.

## Result provenance classes (never mix)

| Class | Files | Meaning |
|---|---|---|
| HISTORICAL / F-only | `results_w2.json` | scalar reduced model; known artefacts (c_rms normalization) — kept for history |
| CURRENT / full-M | `results_w2_fullM.json` | authoritative model outputs on abstract (J_g,J_m,I); all inputs are model assumptions |
| TESTS | `results_test_w2.json`, `benchmark_results.json` | PASS/FAIL evidence, not physics |
| UNCONFIRMED | any xp/S beyond the model | conditional in-model numbers; no real molecule, no real τ |

## Known open items (tracked as GitHub issues)

- #3 (P0) CLOSED: run_full_lindblad() covers decay in all three segments (results_w2_fullM.json -> decay_all_segments); RF-only scope of W2.run documented in robustness_w2.py docstring.
- #6 (P1) OPEN: literature review (`lifetime_validation/LITERATURE_REVIEW.md`, `EVIDENCE_LEDGER.csv`) found no candidate with all W2 requirements; 17.2 ns = FeH TDA computation, 1 µs = model assumption. Atomic-U candidate (7M7 16900 cm-1) identified but not validated (#24 closed #25 open #26 open #27 closed #28 open #29 closed #30 closed).

Any published number must cite the commit and the class above.
