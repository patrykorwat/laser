# Model validity audit — what is computed, what is confirmed, what is assumed

**License:** CC BY 4.0 ([LICENSES.md (root)](../LICENSES.md) + [LICENSES.md](LICENSES.md)). Purpose: no simulation number may
migrate into another document as a "confirmed physical fact" unless it is in column 2.

| Claim / number | Computed (this repo) | Confirmed by experiment/literature | Pure model assumption |
|---|---|---|---|
| Table I of arXiv:2605.00959 (Pm = 0.27–0.47 etc.) | reproduced ≤0.005 (`verify.py`); QuTiP cross-check 5.6e-17 | — (paper's own numbers) | the (Jg,Jm,I) level scheme of a real molecule |
| Pm(I=0) = 0 exactly | proven analytically + 1e-31 numerics | — | ideal two-level I=0, no noise; real residual = sin²(δ/2) from area error |
| Pm(I>0) = 0.43–0.65 (single 2π pulse, W1) | `w1/results_single.json` | — | impulsive limit; (Jg,Jm,I) values; no collisions during ps pulse (λ~2e-5 @3 torr, computed) |
| xp = 99.36% single pass | `w1/results_single.json` (MC, σ_area=0.01 rad) | — | σ_area ≤ 0.01 rad; ideal separation step; U-model (4,5,7/2) with xf=0.007 |
| xp = 99.37% with separation step | `w1/results_separation.json` | — | σ_ion = 1e-21 m² (assumed!), τ_m ≥ 1 µs (assumed), k_ion; purity ≠ yield (yield drops to 0.07 at 100 ns delay) |
| FeH: A_HF(⁵⁷Fe) ≈ −136 MHz | `w1/mol_pipeline.py` (UHF/def2-SVP) | H-atom check 1285 vs 1420 MHz (10% off, no core corr.); S² = 4.72 vs 3.75 (spin contamination) | basis set, no SOC, no core polarization, A_m = A_g assumed |
| FeH: transition 3.78 eV, f=0.094, d=2.55 D, τ_rad ≈ 17 ns | TDA (12 states) | literature: FeH ground X⁴Δ₇/₂ (Λ=2, S=3/2) — used for Jg=3.5, Jm=4.5 | Jm assumed = Jg+1; single decay channel for τ |
| FeH Pm(I>0) = 0.4559 at 2π | impulsive model (A_HF-independent by construction); full model shows A_HF entering at finite Ω | — | mapping molecular Λ,S,Ω → effective (Jg,Jm) |
| W1 robustness beyond scalar two-level | `w1/results_msub.json`: linear pol. → xp ≈ 1.8%; Gaussian beam needs ≤0.1 w0 aperture | — | M-uniform Rabi frequency (stretched state + circular pol.), flat-top beam, single rotational level — **not shown** |
| W2 RF-assisted: Pm up to 0.65 | `w2/results_w2.json` | — | RF matrix elements from 6j; same-phase π pair |
| W3 CPT: S_ss ~ 10⁹–10¹¹ (ng>nm) | `w3/results_w3.json` (Lindblad steady state) | — | decay branching ∝ |c|², Γ=1e-3/ns, cw drive idealization |
| "few torr → >90%" (paper's claim) | refuted: needs P·τ ≤ 0.05 torr·ns | — | kinetic σd; τ=8 ns |
| 2BR/∆int < 1e-5 (paper's claim) | refuted: = 2e-4 | — | — |
| Carrier molecule exists (UCl₄/UF₅/FeCl₃ vapor) | pipeline demo only | UF₆ diamagnetic (Dau et al. JCP; DIRAC case study) | vapor pressure, real spectra, lifetimes — **all open** |

## Environment lock

QC pipeline runs in `.venvqc` (Python 3.12): see `requirements-qc.txt` (pyscf==2.5.0,
numpy==1.26.4, scipy==1.13.1 — pinned because pyscf 2.5 is incompatible with numpy 2.x).
QuTiP cross-check in `.venv`: qutip==5.4.0. Main sims: system python3 + numpy/scipy/matplotlib.
