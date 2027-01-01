# W1 — single broadband 2π pulse (no Ramsey sequence, no dark interval)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Device outline:** [DEVICE_BUILD.md](DEVICE_BUILD.md) (drawings, specs, open items).

**Idea:** one broadband pulse of area exactly 2π on the rms 6j coupling. For I=0 the
single channel has c=1, so U = e^{−iπσx} = −I → Pm(I=0) = 0 exactly at any Ω. For I>0
the 6j spread makes per-channel areas ≠ 2π → population trapped in m.

> [!WARNING]
> **Numbers below are F-only reduced-model results (superseded).** Full M-resolved model: Pm(I>0) ≈ Pm(I=0) for ps pulses (no selectivity); ns hyperfine-resolved 2π pulse with decay: xp ≲ 3% (τ_rad = 17 ns), ≲ 59% (τ = 1 µs) at the unperturbed baseline point — a baseline value, **not an upper bound** (combined perturbations give 46.6–46.7%, see [VALIDATION.md](VALIDATION.md)); Doppler (σ_D ≥ 0.16 GHz) alone reduces it to ~1%. See [MODEL_VALIDITY_AUDIT.md](MODEL_VALIDITY_AUDIT.md).

**F-only model numbers** (`results_single.json`, `results_separation.json`, `results_mol.json`):
Pm(I>0) = 0.43–0.65 at 2π (0.5545 for ²³⁵U-like 4,5,7/2; flat for Ω/2π ≳ 5 GHz);
Pm(I=0) = sin²(δ/2) from area error → σ_area ≤ 0.01 rad gives xp = 99.36% single pass
(conditional in-model result, not an experiment); collisions during a 1 ps pulse ~2e-5
at 3 torr (negligible); pulse energy ~1.7 µJ @ 1 ps (w0=100 µm, d=1 D).

## Limits of the claim (added after validation, `m_sublevel.py` → `results_msub.json`)
The 99.36% figure is valid only for an **exact scalar two-level** system with area control 0.01 rad.
The reduced F-only model has no M sublevels, polarization or beam profile. Tested:
- **Linear polarization, I=0, J→J+1:** Rabi frequency ∝ √((J+1)²−M²) differs per M ⇒ no common
  2π area; Pm(I=0) ≈ 0.21–0.29 (best calibration) ⇒ S ≈ 2, xp ≈ 1.8% — W1 selectivity collapses
  (the echo is immune: U2U1 = 1 for any per-M Rabi frequency).
- **Stretched state + circular polarization** restores a true two-level system (needs optical pumping to M=±J).
- **Gaussian beam:** σ_area = 0.01 rad needs ~0.16% amplitude uniformity; a Gaussian aperture of 0.05 w0
  (0.5% of beam power) gives xp 99.5%, 0.1 w0 → 92%, 0.2 w0 → 43% — needs a flat-top beam.
- **Rotational distribution:** single-(J,branch) fraction at 300 K is ≤15% (FeH), ~1% (heavy, B=0.05 cm⁻¹);
  other levels need their own 2π area ⇒ rotational cooling/state selection required.
- Pulse energy checked: 1.7 µJ = peak intensity × πw0² × t_p (flat-top); a Gaussian beam with the same on-axis peak needs 0.82 µJ (πw0²/2). Consistent.

## Status
**Read [MODEL_VALIDITY_AUDIT.md](MODEL_VALIDITY_AUDIT.md) first**: the full M-resolved model (`full_M_model.py`) shows no selectivity for ps (impulsive) pulses; the numbers above are valid only within the F-only reduced model. With decay (`slow_pulse_decay.py` → `results_slow.json`) the ns hyperfine-resolved regime gives xp ≲ 3% (τ_rad = 17 ns) and ≲ 59% (τ = 1 µs).

**Validation:** [VALIDATION.md](VALIDATION.md) — thesis-by-thesis status across all W1 analyses (scalar vs full-M model, M-spread, beam profile, decay).

## Files
- `single_pulse.py` — true single-pulse model + area-jitter MC → `results_single.json`
- `separation_sim.py` — separation-step (ionization sink) model → `results_separation.json`
- `robustness.py` — collisions/Doppler/isotope shift/Zeeman/polarization/pulse shape/dark decay → `results_robust.json` (~2.5 min)
- `quadrupole.py` — quadrupole B scan → `results_quad.json` (B irrelevant at ≤7%)
- `test_w1.py` — regression tests (Lindblad vs unitary, convergence, positivity, analytics)
- `slow_pulse_decay.py` — full M model + Lindblad decay → `results_slow.json` (~2 min)
- `full_M_model.py` — full |J M_J>|I M_I> model → `results_fullM.json`
- `m_sublevel.py` — M-sublevel / beam / rotation limits of the W1 claim → `results_msub.json`
- `mol_pipeline.py` — PySCF molecule→parameters pipeline (`.venvqc`) → `results_mol.json`
- `figs/` — fig_alt_w1_omega.png, fig_workaround_2pi.png, fig_workaround_enrichment.png
- `m_sublevel.py`, `full_M_model.py`, `slow_pulse_decay.py` — robustness extensions (M-sublevels, full M model, slow pulse + Lindblad decay); results_msub/fullM/slow.json

## Run (from repo root)
```bash
python3 w1/single_pulse.py
python3 w1/separation_sim.py
.venvqc/bin/python w1/mol_pipeline.py   # needs uv-created venv, see sim2605/REPRODUCIBILITY.md
```
