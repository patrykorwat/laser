# Model validity audit — what is computed, what is confirmed, what is assumed

**License:** CC BY 4.0 ([LICENSES.md (root)](../LICENSES.md) + [LICENSES.md](LICENSES.md)). Purpose: no simulation number may
migrate into another document as a "confirmed physical fact" unless it is in column 2.

| Claim / number | Computed (this repo) | Confirmed by experiment/literature | Pure model assumption |
|---|---|---|---|
| Table I of arXiv:2605.00959 (Pm = 0.27–0.47 etc.) | reproduced ≤0.005 (`verify.py`); QuTiP cross-check 5.6e-17 | — (paper's own numbers) | the (Jg,Jm,I) level scheme of a real molecule |
| Pm(I=0) = 0 exactly | proven analytically + 1e-31 numerics | — | ideal two-level I=0, no noise; real residual = sin²(δ/2) from area error |
| W2 RF-assisted: Pm up to 0.65 | `w2/results_w2.json` | — | RF matrix elements from 6j; same-phase π pair |
| W3 CPT: S_ss ~ 10⁹–10¹¹ (ng>nm) | `w3/results_w3.json` (Lindblad steady state) | — | decay branching ∝ |c|², Γ=1e-3/ns, cw drive idealization |
| "few torr → >90%" (paper's claim) | refuted: needs P·τ ≤ 0.05 torr·ns | — | kinetic σd; τ=8 ns |
| 2BR/∆int < 1e-5 (paper's claim) | refuted: = 2e-4 | — | — |
| Carrier molecule exists (UCl₄/UF₅/FeCl₃ vapor) | pipeline demo only | UF₆ diamagnetic (Dau et al. JCP; DIRAC case study) | vapor pressure, real spectra, lifetimes — **all open** |

W1-specific rows (single 2π pulse, separation step, FeH/QC pipeline, M-sublevel analysis) moved to [`../w1/MODEL_VALIDITY_AUDIT.md`](../w1/MODEL_VALIDITY_AUDIT.md).

## Environment lock

QC pipeline runs in `.venvqc` (Python 3.12): see `requirements-qc.txt` (pyscf==2.5.0,
numpy==1.26.4, scipy==1.13.1 — pinned because pyscf 2.5 is incompatible with numpy 2.x).
QuTiP cross-check in `.venv`: qutip==5.4.0. Main sims: system python3 + numpy/scipy/matplotlib.
