# W1 validation — thesis-by-thesis status across all W1 analyses

**License:** CC BY 4.0 ([../LICENSES.md](../LICENSES.md)). All scripts rerun on 2026-12-29; results in `results_*.json`.

| # | Thesis | Status | Evidence |
|---|---|---|---|
| 1 | Single 2π pulse: Pm(I=0) = 0 exactly | **TRUE in the scalar F-model** (2.3e-32, any Ω); **TRUE in the full M-resolved model for a stretched σ⁺ (true two-level) state** (2.3e-32 at all Ω/A, `results_fullM.json`) | `single_pulse.py`, `full_M_model.py` |
| 2 | Same, for generic polarization / M-spread | **FALSE beyond the scalar model**: π-polarization with uniform M_J gives Pm(I=0) = 0.2357 (full M model), linear pol. rms-calibrated 0.2196 (`results_msub.json`) → S ≈ 2.5, xp ≈ 1.7%. W1 needs a **stretched-state σ⁺ scheme** (optical pumping into M=±J) or scalar-model conditions | `full_M_model.py` (4,5,3.5) pi_q0 vs stretched |
| 3 | Pm(I>0) = 0.43–0.65 at 2π | **TRUE in F-only model** (0.5545 for 4,5,7/2, flat Ω/2π ≳ 5 GHz); full-M model gives 0.22–0.27 at Ω/A ~ 1–10 with unpolarized nuclear spin — **initial-state convention matters** (thermal-F vs unpolarized-I); reconcile before device claims | `results_single.json` vs `results_fullM.json` |
| 4 | Area error δ ⇒ Pm(I=0) = sin²(δ/2) | **TRUE** (analytic two-level; MC confirms: σ=0.01 rad → 2.5e-5 → xp 99.36%) | `results_single.json` W1_mc_area_jitter |
| 5 | Beam spatial profile matters | **TRUE**: Gaussian TEM00 calibrated on axis — aperture/w0 = 0.05 keeps Pm(I=0)=2.1e-5 but uses only 0.5% of beam power; aperture 0.2 → Pm(I=0)=5e-3, xp 43%. Required amplitude uniformity for 0.01 rad: **0.16%** → top-hat shaper mandatory | `results_msub.json` C |
| 6 | Rotational distribution | single-J fraction at 300 K: 15% (FeH, B=6.5 cm⁻¹), 0.6% (B=0.01 cm⁻¹) — but per the paper every R is an independent subspace with the same (Jg,Jm,I), so this limits *per-line* rate, not selectivity | `results_msub.json` D + paper §Robustness |
| 7 | Slow pulse + decay during pulse (Lindblad) | internal checks pass (trace/herm/min-eig ~1e-17); Pm(I=0)=2.3e-32 without decay; with τ_rad = 17.2 ns decay the trapped fraction is reduced — see `results_slow.json`; separation lifetime rule τ_m > 100×delay | `slow_pulse_decay.py`, `results_slow.json` |
| 8 | Separation step: purity vs yield | xp = 99.37% is **HISTORICAL / F-only** (`separation_sim.py` uses `sim2605.sim.System`, Pm(I>0)=0.5545); **full-M chain** (`separation_fullM.py`, baseline Pm + MC area jitter σ=0.01 rad): best xp = **58.45%** at τ=1 µs (decay floor dominates), **98.60%** in the decay-free unitary variant — `results_separation_fullM.json`; yield 0.54 @1 ns → 0.07 @100 ns (F-only); FeH-model case kept separate (xf = 0.02119); σ_ion = 1e-21 m² is an assumption; collisions during delay included | `results_separation.json` (F-only), `results_separation_fullM.json` |
| 9 | QC molecule pipeline (FeH) | runs; A_HF(⁵⁷Fe) ≈ −136 MHz (H-atom calibration 1285 vs 1420 MHz — ~10% basis error, no core corr.); S² = 4.72 vs 3.75 (spin contamination); transition 3.78 eV, f=0.094, d=2.55 D, τ_rad ≈ 17 ns; FeH Pm(I>0)=0.4559 at 2π. A_HF enters only at finite Ω (impulsive Pm is A_HF-independent — by design) | `results_mol.json` |

## Robustness budget and cooling (`robustness.py` → `results_robust.json`, `cooling_combined.py` → `results_cooling.json`)

Full M-resolved model with decay, reference point (4,5,7/2), Ω/A_g = 10, τ = 1 µs, xf = 0.007 → **baseline xp = 58.8%** (Pm(I=0)=1.2e-3, Pm(I>0)=0.253). Each perturbation applied separately:

| Perturbation | xp | Note |
|---|---|---|
| collisions 0.1 / 1 / 3 / 10 torr | 49.5 / 20.6 / 9.3 / 3.5 % | need ≲ 0.1 torr |
| Doppler 300 K, U-like (500 nm, σ_D = 0.163 GHz), Ω/A=10 | **1.2 %** | σ_D ≫ Ω/2π ≈ 0.3 GHz — kills selectivity |
| Doppler 300 K, FeH-like (328 nm, σ_D = 0.64 GHz) | 1.3 % | same |
| Zeeman 0.5 / 5 / 50 G | 58.8 / 58.1 / 0.9 % | shield to ≲ 5 G |
| polarization impurity 1e-4 / 1e-3 / 1e-2 / 0.1 | 58.4 / 54.6 / 33.0 / 6.5 % | need ≲ 1e-3 |
| Gaussian pulse, same area | 60.8 % | harmless |
| isotope shift, laser on I=0 line | Pm(I=0) unchanged | only I>0 yield changes |

**Does an assumed narrower Doppler width help? YES at Ω/A = 10** (GH quadrature, 9 nodes; the Ω/A = 3 case is non-monotonic, see the caveat at the end of this paragraph): σ_D = 0.163 GHz (300 K) → xp 1.15 %; σ_D = 0.016 GHz (~2.9 K equivalent) → **57.5 %**; σ_D ≤ 0.005 GHz (~0.3 K) → **58.8 %** (= baseline). Below σ_D ≈ 16 MHz Doppler is negligible vs Ω/2π ≈ 0.3 GHz. "Cooling" here = an ASSUMED σ_D (molecular-beam-like), not a simulated cooling process. Combined SELECTED perturbations (`results_cooling.json` → `combined`; isotope shift not included): 300 K → xp 4.7 %; cooled 10 MHz → 46.6 %; no Doppler → 46.7 %. The collision rate is computed once at 0.1 torr/300 K background and reused for cooled cases. Caveats: robustness rows are one-effect-at-a-time (no formal upper bound; combined case exists only in `results_cooling.json`); collision model is phenomenological (√(2γ)P_m dephasing convention); GH quadrature convergence of the FINAL xp vs node count (`results_quad_conv.json`): cooled case converged exactly (46.572% at 5–31 nodes), 300 K combined case converges to 5.5% at 31 nodes (9-node value 4.7%); no real molecule spectrum yet. **Non-monotonicity caveat at Ω/A = 3** (`results_cooling.json::cooling_scan`): xp(σ_D) = 7.3% at σ_D = 163 MHz, dips to **1.4% at σ_D = 50 MHz** (Pm(I=0) = 0.121 — larger than the 0.014 at 163 MHz), then rises to 12.5% at 16 MHz and 23.0% at 5 MHz. At Ω/A = 3, Ω/2π ≈ 90 MHz, so σ_D = 50 MHz is comparable to the Rabi bandwidth and a Doppler-shifted velocity class can be pushed into resonance with a hyperfine component — a plausible resonance explanation for the dip, not obviously a quadrature artefact (GH node convergence was verified for the 300 K Ω/A = 10 point: `GH_convergence_Pm_I0`, 0.139 → 0.115 over 5–15 nodes; other points not node-scanned).

## Conventions and interpretation corrections (review round 2)

- **`xp` means the idealized optical product fraction** (`xp_ideal`), computed from the
  modeled optical selectivity S via Eq. (2) — it assumes perfect collection of the
  excited fraction and an ideal separation step. It is **not** a product assay; the code
  does not model recovery, transport, collector losses or chemistry. 58.8% is the
  in-model baseline, **not a proven upper bound**: `robustness.py` applies one
  perturbation at a time; a combined scenario exists only in `results_cooling.json`
  (300 K + all → xp 4.8%; cooled 10 MHz + all → 46.6%).
- **Doppler at high Ω:** relative selectivity survives (Ω/A=100: S = 11.9) but the
  absolute excited yield collapses (Pm(I>0) = 0.0022) — trade-off, not zero contrast.
- **Quadrupole:** `quadrupole.py` is unitary-only and assumes B_m = 1.5·B_g (model
  assumption, not computed). Decay-inclusive point added (`test_main_system.py`):
  at B_q = A, τ→∞, Ω/A=10: Pm(I>0) 0.2521 → 0.2410 (−4%), Pm(I=0) ~ 1.3e-9.
- **Conventions fixed in code:** polarization impurity uses amplitude √(fr/2) per
  component (total intensity fr); collision Lindblad uses √(2γ_coll)·P_m so optical
  coherence decays exactly at the collision rate γ_coll.
- **Regression tests now cover the main system** (4,5,7/2): `test_main_system.py` —
  6/6 PASS (solver convergence 3e-12, trace 5.6e-17, Hermiticity 1.3e-16, PSD min-eig
  −1.1e-17, Lindblad→unitary 6.4e-10, quadrupole+decay) → `results_test_main.json`.

## Bottom line for W1

Two variants must be kept separate: the **original ps broadband single 2π pulse has zero selectivity in the full M-resolved model** (impulsive limit: nuclear spin is a spectator, `results_fullM.json` — the F-only Pm(I>0)=0.43–0.65 is an artefact of the reduced model), while the **ns hyperfine-resolved 2π pulse (Ω/A_g ≲ 10–30, t_p ≈ 1–33 ns at A_g = 30 MHz) keeps selectivity but is decay-limited** (xp ≲ 3% at τ=17 ns, 58.8% at τ=1 µs).

The core thesis (2π pulse separates I=0 from I>0 with Pm(I=0)=0) is **validated in the scalar and stretched-state full-M models**, but **conditional**: it requires (i) area control σ ≤ 0.01 rad, (ii) a true two-level (stretched σ⁺) or scalar-F situation — generic polarization gives Pm(I=0) ≈ 0.24, (iii) beam amplitude uniformity ~0.16% (top-hat), (iv) a metastable m state surviving the separation delay, (v) a real carrier molecule (still open). All are in-model statements; none are experimental yet.
