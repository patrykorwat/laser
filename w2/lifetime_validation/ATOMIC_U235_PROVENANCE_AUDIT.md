# ATOMIC_U235_PROVENANCE_AUDIT.md — code vs ledger vs JSON (issue #27)

**License:** CC BY 4.0.

## Finding (confirmed)

Commit `3ccce32` shipped `results_atomic_U235.json` / `results_atomic_U235_OmA10.json` that
were **not reproducible from the committed source; exact origin not established**:

- `decay_tau232_Om50GHz.n_emit_total = null` — impossible from `round(f1["n_emit_total"], 5)`;
  `n_emit_RF` key missing entirely.
- Parameters in code did not match the ledger (see ATOMIC_U235_SOURCE_AUDIT.md).

**Action taken:** both JSONs are withdrawn from the repo (git rm). `atomic_u235.py` now
refuses to run until A(⁷M₇,²³⁵U) is transcribed from Gangrsky under #30, and writes all
n_emit keys itself. Any future atomic-U JSON must be regenerable from a pinned SHA via
`reproducibility/rerun.sh`.

## Rule

A results JSON enters the repo only if `rerun.sh <SHA>` reproduces it byte-comparable
(SHA256 in `last_audit_manifest.json`). Hand-edited JSONs are forbidden.
