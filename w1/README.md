# W1 — single broadband 2π pulse (no Ramsey sequence, no dark interval)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Idea:** one broadband pulse of area exactly 2π on the rms 6j coupling. For I=0 the
single channel has c=1, so U = e^{−iπσx} = −I → Pm(I=0) = 0 exactly at any Ω. For I>0
the 6j spread makes per-channel areas ≠ 2π → population trapped in m.

**Verified numbers** (`results_single.json`, `results_separation.json`, `results_mol.json`):
Pm(I>0) = 0.43–0.65 at 2π (0.5545 for ²³⁵U-like 4,5,7/2; flat for Ω/2π ≳ 5 GHz);
Pm(I=0) = sin²(δ/2) from area error → σ_area ≤ 0.01 rad gives xp = 99.36% single pass
(conditional in-model result, not an experiment); collisions during a 1 ps pulse ~2e-5
at 3 torr (negligible); pulse energy ~1.7 µJ @ 1 ps (w0=100 µm, d=1 D).

## Files
- `single_pulse.py` — true single-pulse model + area-jitter MC → `results_single.json`
- `separation_sim.py` — separation-step (ionization sink) model → `results_separation.json`
- `mol_pipeline.py` — PySCF molecule→parameters pipeline (`.venvqc`) → `results_mol.json`
- `figs/` — fig_alt_w1_omega.png, fig_workaround_2pi.png, fig_workaround_enrichment.png

## Run (from repo root)
```bash
python3 w1/single_pulse.py
python3 w1/separation_sim.py
.venvqc/bin/python w1/mol_pipeline.py   # needs uv-created venv, see sim2605/REPRODUCIBILITY.md
```
