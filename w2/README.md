# W2 — RF-assisted π–RF–π (same-phase optical pulses, RF on the I>0 hyperfine only)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Spec-lock #43 (contract v2 + aneks v2.1, issue #43):** the frozen semantics of this model — K criterion (τ/t_RF ≥ K, K=100), t_RF = π/Ω_RF (rad/s; `static_transverse` vs `resonant_rwa`), three disjoint `b_state`s, `unknown` serialization, β = Aki·τk ≤ 1 guard, applicability aggregation — are implemented as pure functions in [contract.py](contract.py) (no simulation) and unit-tested in [test_contract.py](test_contract.py) (runs in FAST). `reproducibility/validate_ledger.py` enforces the β guard, the blocker registry, and rejects silent-zero patterns (`fillna(0…)`, `or 0.0`, `.get(<phys>, 0.0)`); `check_results_consistency.py` validates the optional contract metadata schema on results (pre-#43 results without the new keys remain valid). All current W2 results are labeled `static_transverse_coupling` — they are NOT the resonant-RF model (#43).

**Theory & validation criteria:** [THEORY.md](THEORY.md) — W2 is defined independently of W1; the only physical anchor is the exact dark RF channel for I=0 (U_RF = 1 ⇒ Pm(I=0) = 0 algebraically).

**Idea:** optical broadband π pulse → RF π pulse on a hyperfine ΔF′=±1 transition inside
the excited manifold m (exists only for I>0; U_RF = 0 for I=0) → second optical π pulse
with the **same phase** (not time-reversed). For I=0, U1² = −I → Pm(I=0) = 0 exactly for
all RF parameters. No dark interval.

**Verified numbers — two model levels, kept separate (same doc-drift risk as issue #29):**
- F-only scalar model — **HISTORICAL** (`results_w2.json`, `rf_assisted.py`): Pm(I>0) up to
  **0.65** (1,2,1/2), 0.59 (2,3,5/2), 0.55 (4,5,7/2) at the optimal RF area; Pm(I=0) = 0 exactly.
  At broadband Ω these F-only values are normalization artefacts (see the model-hierarchy table in [THEORY.md](THEORY.md)).
  Note: `rf_assisted.py` also differs from the full-M path in the RF segment itself — it evolves with
  the 6j coupling matrix WITHOUT `H_f`, and includes a short free-evolution interval (`Utau`); see
  [MODEL_VS_DOCS_AUDIT.md](MODEL_VS_DOCS_AUDIT.md) items 2/4.
- Full M-resolved model — **CURRENT** (`results_w2_fullM.json`, corrected I_x RF operator):
  Pm(I>0) = **0.74–0.95** at Ω/2π = 50 GHz, Pm(I=0) = 0 exactly — see "Full-M results" below.

## Files
- `rf_assisted.py` — W2 sequence model (F-only scalar `sim.System`) + RF-area/τ scan → `results_w2.json`
- `robustness_w2.py` — **full M-resolved model** (stretched σ⁺, reusing `w1/full_M_model.py`) → `results_w2_fullM.json`
- `test_w2.py` — analytic anchors + regression tests (15/15 PASS) → `results_test_w2.json`
- `THEORY.md` — independent definition, model hierarchy, validation criteria, open items
- `figs/fig_workaround_compare.png` — W1 vs W2 vs patented baseline comparison

## Audit modes (FAST vs FULL)

- `bash w2/reproducibility/rerun.sh <SHA> --fast` — sub-second static/test gate: comparator
  tests, evidence-ledger + docs validation, artifact consistency. Does NOT re-run the model;
  the manifest says so explicitly. Use as the daily quality gate.
- `bash w2/reproducibility/rerun.sh <SHA> --full` — reference audit: re-runs all model
  scripts on ATX, compares JSONs, manifest with per-script wall/cpu seconds and host metrics.
  Run after model/input/dependency changes and before publication. FAST is never reported
  as full reproducibility.

## Run (from repo root)
```bash
python3 w2/rf_assisted.py
python3 w2/robustness_w2.py
python3 w2/test_w2.py
```

## Full-M results (`results_w2_fullM.json`) — corrected after the RF-operator bug fix

**Bug fixed in the follow-up commit:** the first version used `spin_ops(I)[0]`, which is **J_z,
not I_x** — so it simulated phase shifts, not Δm_I transitions. With the correct
I_x = (I₊+I₋)/2 (guarded by test `fullM_RF_operator_is_Ix_not_Iz`), the picture changes completely.
The unitary and decay branches now use the **same Hamiltonian during RF** (H_hfs included).

- **Broadband optical π (Ω/2π = 50 GHz): Pm(I>0) = 0.74–0.95** (0.794 for (4,5,7/2) @ RF area 4.26 → t_RF = 4.26/(2π·10 MHz) ≈ 67.7 ns;
  0.946 (1,2,1/2); 0.803 (2,3,5/2); 0.740 (1,2,8.5)) and **Pm(I=0) = 0 exactly**. With I_x the
  mechanism works broadband — the earlier "broadband ≈ 0" was an artefact of the I_z bug.
- Ω/A_g = 10 (t_pi = π/Ω = 1.67 ns at A_g = 30 MHz): Pm(I>0) = 0.81 / 0.95 / 0.85 / 0.74, Pm(I=0) = 0 exact.
- **Doppler 300 K is NOT a killer for W2 at broadband**: Pm(I>0) = 0.79, Pm(I=0) = 1.7e-5
  (residual from detuning during the optical π, ~(δ/Ω)²) → S = 4.7e4, xp = 99.7% in-model.
  This differs from W1, where Doppler at 300 K killed the hyperfine-resolved operating point.
- **Decay during the RF pulse remains the binding constraint**: RF π at 10 MHz = **50 ns**
  (not 100 ns — earlier text was wrong). At τ_m = 17.2 ns: Pm(I=0) = 0.98 (selectivity gone).
  At τ_m = 1 µs: Pm(I=0) = 6.8e-5, Pm(I>0) = 0.79. Faster RF (100 MHz → 10 ns) helps:
  τ=17.2 ns → Pm(I=0) = 0.33; τ=1 µs → 0.0067. → W2 needs τ_m ≫ t_RF.
- **Decay in all segments (issue #3, resolved):** `run_full_lindblad()` — optical-pulse
  emission is ~5e-4 at 50 GHz (negligible) but ~0.077 at Ω/A_g=10 with τ=17.2 ns (Pm(I>0)
  0.708 full vs 0.737 RF-only) — see `results_w2_fullM.json` → `decay_all_segments` and
  `LINDblad_AUDIT.md`.
- Tests (`test_w2.py`, 15/15 PASS): Pm(I=0)=0 exact (both models), U_RF = I for I=0,
  RF operator is off-diagonal (I_x), unitarity 1.8e-15, decay segment trace/Hermiticity/PSD
  (2.6e-16 / 2.3e-16 / −2e-9), regression vs `results_w2_fullM.json`.

> **MODEL STATUS (issue #43):** all W2 results in this folder are outputs of the **time-independent normalized transverse coupling (I_x) RF model** (time-independent H in both unitary and Lindblad
> branches — see `THEORY.md` model-status note). They are valid for that Hamiltonian but are
> **not evidence for a resonant RF drive**; S/xp values must not be cited as confirming the
> resonant mechanism. The I=0 dark channel (Pm(I=0)=0 exactly) holds within the model.

**Bottom line:** with the corrected RF operator, W2's selectivity survives broadband pulses
and 300 K Doppler in the full-M stretched model; the open requirements are a metastable
m state with τ_m ≫ 50 ns RF pulse, and — as with W1 — a real carrier molecule (none
identified; UF₆ excluded). All numbers are model outputs on abstract (J_g,J_m,I), not
measurements.
