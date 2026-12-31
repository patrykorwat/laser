# W3 — limitations and unresolved questions (issue #42)

All items reference code, data, or docs in this repository. Nothing here is an
operational instruction; it is an account of interpretation limits only.

## Mathematical / model-assumption limits
- Dark-state suppression is a property of the implemented Liouvillian (kernel of Cᵀ for
  ng > nm) at the demonstration inputs — `w3/cpt_steady.py`, `sim2605/sim.py`. It is a
  model statement, not a measurement (`w3/EVIDENCE_LEDGER.csv` W3L-003).
- Branching is assumed ∝ |c|² per decay column (`cpt_steady.py steady_state()`); real
  branching data is not part of W3 (W3L-006).
- Steady state presupposes cw drive maintained indefinitely and a decay channel fast
  enough to pump; Γ = 10⁻³/ns is a demonstration value, not a measured lifetime
  (W3L-005; real U lifetime provenance lives in `w2/lifetime_validation/`).

## Numerical limits
- Steady state is solved by `lstsq` on the Liouvillian with a trace constraint
  (`cpt_steady.py`); Pm(I>0) ~ 1e-10 is at the edge of numerical precision — values that
  small should be read as "suppressed", not as exact numbers.
- No uncertainty analysis is attached to any W3 number.

## Input-data limits
- The five systems are demonstration choices, not a real atom; Om/2π = 50 GHz and
  Γ = 10⁻³/ns are demonstration inputs (W3L-004/005/007). No physical parameter in W3
  is sourced from literature.

## Independent-validation limits
- `results_w3.json` is model output only; no experimental or independent-code
  validation exists for W3. Provenance of the historical artifact (commit/env) is
  unknown and marked as such in `results_w3.manifest.json`.
- Technological readiness and any deployment path are out of scope and not assessed.

## Known vs unresolved
- Known: model-level dark-state mechanism, S_ss ordering (ng>nm vs ng=nm), validator
  coverage (`check_results.py`), import safety (`test_w3.py`).
- Unresolved: physical transition choice, real decay/branching data, finite-time and
  noise behavior, experimental validation. Missing evidence is listed in
  `EVIDENCE_LEDGER.csv` with status unknown/provisional — no values were invented.
