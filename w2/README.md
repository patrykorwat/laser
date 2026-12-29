# W2 — RF-assisted π–RF–π (same-phase optical pulses, RF on the I>0 hyperfine only)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Theory & validation criteria:** [THEORY.md](THEORY.md) — W2 is defined independently of W1; the only physical anchor is the exact dark RF channel for I=0 (U_RF = 1 ⇒ Pm(I=0) = 0 algebraically).

**Idea:** optical broadband π pulse → RF π pulse on a hyperfine ΔF′=±1 transition inside
the excited manifold m (exists only for I>0; U_RF = 0 for I=0) → second optical π pulse
with the **same phase** (not time-reversed). For I=0, U1² = −I → Pm(I=0) = 0 exactly for
all RF parameters. No dark interval.

**Verified numbers** (`results_w2.json`): Pm(I>0) up to **0.65** (1,2,1/2), 0.59 (2,3,5/2),
0.55 (4,5,7/2) at the optimal RF area; Pm(I=0) = 0 exactly (max 0.0 over the scan).

## Files
- `rf_assisted.py` — W2 sequence model (F-only scalar `sim.System`) + RF-area/τ scan → `results_w2.json`
- `robustness_w2.py` — **full M-resolved model** (stretched σ⁺, reusing `w1/full_M_model.py`) → `results_w2_fullM.json`
- `test_w2.py` — analytic anchors + regression tests (6/6 PASS) → `results_test_w2.json`
- `THEORY.md` — independent definition, model hierarchy, validation criteria, open items
- `figs/fig_workaround_compare.png` — W1 vs W2 vs patented baseline comparison

## Run (from repo root)
```bash
python3 w2/rf_assisted.py
python3 w2/robustness_w2.py
python3 w2/test_w2.py
```

## Full-M results (`results_w2_fullM.json`) — important corrections to the F-only numbers

- **Broadband optical π (Ω/2π = 50 GHz): Pm(I>0) ≈ 0** (0.0000–0.0001 for all scanned systems).
  In the full-M stretched model the second same-phase π rephases the first: the F-only
  Pm(I>0) ≈ 0.55–0.65 was an artefact of the c_rms multi-channel normalization, not physics.
- **Hyperfine-resolved optical pulse (Ω/A_g = 10, t_pi = 3.3 ns): Pm(I>0) = 0.29 (4,5,7/2),
  0.82 (1,2,8.5), 0.23 (2,3,5/2) and Pm(I=0) = 0 exactly** (unitary). The W2 mechanism survives
  in the full model only in this ns regime — same condition as W1.
- **Decay during the RF pulse is the killer**: RF π at 10 MHz lasts 100 ns. At τ_m = 17.2 ns,
  Pm(I=0) = 0.997 (selectivity gone); even at 100 MHz RF (10 ns), τ=17.2 ns gives Pm(I=0) = 0.44.
  Only τ_m ≳ 1 µs keeps Pm(I=0) ≤ 1e-2 (with Pm(I>0) ≈ 0.02–0.09 at these points).
  → W2 needs the same metastable m state as W1, **plus** an RF π shorter than τ_m.
- **Doppler 300 K kills the yield**: Pm(I>0) → ~1e-4 at σ_D = 0.163 GHz. The huge S / xp ≈ 99% in
  `doppler_300K*` are the 0-denominator artefact (Pm(I>0) ≈ 0 — nothing is excited), NOT a result.
  Cooling to σ_D ≲ 16 MHz is required, as in W1.

**Bottom line:** W2's "Pm(I=0)=0 exactly" holds in the full-M stretched model, but only for a
hyperfine-resolved ns optical pulse with a metastable m state and a cooled beam — the same
open items as W1 (no real carrier molecule, τ_m and RF power unproven).
