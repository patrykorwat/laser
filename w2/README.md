# W2 — RF-assisted π–RF–π (same-phase optical pulses, RF on the I>0 hyperfine only)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Idea:** optical broadband π pulse → RF π pulse on a hyperfine ΔF′=±1 transition inside
the excited manifold m (exists only for I>0; U_RF = 0 for I=0) → second optical π pulse
with the **same phase** (not time-reversed). For I=0, U1² = −I → Pm(I=0) = 0 exactly for
all RF parameters. No dark interval.

**Verified numbers** (`results_w2.json`): Pm(I>0) up to **0.65** (1,2,1/2), 0.59 (2,3,5/2),
0.55 (4,5,7/2) at the optimal RF area; Pm(I=0) = 0 exactly (max 0.0 over the scan).

## Files
- `rf_assisted.py` — W2 sequence model + RF-area/τ scan → `results_w2.json`
- `figs/fig_workaround_compare.png` — W1 vs W2 vs patented baseline comparison

## Run (from repo root)
```bash
python3 w2/rf_assisted.py
```
