# RESEARCH_STATUS.md — W1 + W2 + W3 scientific assessment (stages 1–5; read-only audits, no simulations run)

**Date:** 2027-01-01. **W3 baseline:** commit `5018ed2` (issues #34–#42 closed).
**Update 2027-01-01 ~14:50 CET:** the isotope-selectivity run (`sel7`) **finished** —
`w2/results_isotope_selectivity.json` committed with run log `w2/results_isotope_selectivity.run.log`;
executing commit on ATX: `cb85d29` (includes the `t_eval=[T]` memory fix; the only later change,
`solver_steps=-1`, is metadata-only and does not affect results). Validation: 14/14 decay cases PASS
(non-negativity + emission balance), variant-alignment check PASS. **Result (same day):** at the ²³⁵U-optimal point (RF area 5.067, τ=232 ns,
measured Gangrsky A/B) the model gives **S₂₃₅/₂₃₃ = 0.999 (Om50GHz)** — i.e. no isotope selectivity —
and **S₂₃₅/₂₃₃ = 1.174 (OmA10)**. Both are time-independent-RF-coupling model outputs (see #43 caveat), not
resonant-RF evidence. See §1 (W2) and §7.

Method: this document only reads code, docs, saved JSONs, ledgers and references already in the repo.
No model was run, no input changed, no issue closed. Unknowns are marked unknown.

> ## ⚠ MODEL-STATUS FINDING (issue #43, 2027-01-01)
> Code audit: both W2 implementations use a **time-independent RF coupling representation** —
> in `w2/robustness_w2.py`, `H = ½Ω_RF·H_rf + H_f` with `H_rf` = unit-rms `I_x` on the m-block,
> identically in `expm()` and the Lindblad RHS; in `rf_assisted.py` a separate time-independent
> F-basis (6j) coupling matrix (the two representations differ mathematically). No RF carrier,
> no time dependence, no RF rotating-frame detuning term in either. (The full-M term is
> unit-RMS-normalized: a mathematical operator, not a calibrated field amplitude.)
> **Consequence: every W2 number below (including S≈2.5 and the sel7 S≈0.999/1.174) is a solution of
> the time-independent RF-coupling model — NOT of a resonant RF drive.** Note the A/B distinction:
> the RF coupling matrix itself does not depend on A/B, but `H_f` does, so the full evolution is
> not necessarily insensitive to A/B (S≈0.999 is consistent with weak A/B dependence of the coupling,
> not a proof of it). The results are kept and are
> numerically valid for that Hamiltonian, but they must not be cited as physical evidence for
> the resonant-RF mechanism. The I=0 dark-channel identity (Pm(I=0)=0) remains exact within the
> model. W3 (separate CPT model) is unaffected by this specific issue; W1 was audited independently (#45, `w1/MODEL_VS_DOCS_AUDIT.md`) and shows no analogous RF-carrier issue.

---

## 1. What the computations already show

### W2 (RF-assisted π–RF–π, same phase) — `w2/`
- **Algebraic anchor (model-level identity, exact at zero detuning δ=0):** for I=0 the RF operator
  is identically zero, so U_RF = 1 and two same-phase π pulses give Pm(I=0) = 0 **exactly** for any
  RF parameters at δ=0 (with Doppler δ≠0 the residual is ~(δ/Ω)², ~1.7e-5 at 300 K).
  Verified numerically to 0.0 in both scalar and full-M models — `w2/test_w2.py`,
  `w2/results_w2_fullM.json`, `w2/THEORY.md` §2. This is a mathematical identity, not a measurement.
- **Full-M unitary selectivity on abstract systems:** Pm(I>0) = 0.74–0.95 at Ω/2π = 50 GHz
  (e.g. 0.794 for (4,5,7/2) at RF area 4.26), Pm(I=0) = 0 exactly — `w2/results_w2_fullM.json`,
  `w2/README.md`. Requires the corrected RF operator I_x (the earlier I_z bug is fixed and
  regression-tested: `fullM_RF_operator_is_Ix_not_Iz`).
- **Doppler:** at 300 K (σ_D = 0.163 GHz, model assumption A10) broadband W2 keeps
  Pm(I=0) ≈ 1.7e-5, S ≈ 4.7e4 — `results_w2_fullM.json::doppler_300K`. Model-only; beam width unmeasured.
- **Decay is the binding constraint:** RF π at 10 MHz = 50 ns; with τ_m = 232 ns (measured for
  ⁷M₇ U I, LIT-016) Pm(I=0) ≈ 0.29 → S ≈ 2.5–2.7; at τ = 1 µs (assumption) Pm(I=0) = 6.8e-5 —
  `results_w2_fullM.json::decay_all_segments`, `w2/results_atomic_U235.json` (S≈2.5 at the measured
  A(7M7,235U) = −170.39(5) MHz, Gangrsky 1997 Table 1). W2 needs **τ_m ≫ t_RF** (≳100 MHz RF or a
  longer-lived state) — `w2/TECHNICAL_FEASIBILITY.md` requirement ledger.
- **Atomic-U run on measured parameters:** unitary Pm(I>0) = 0.77, Pm(I=0) = 0 exact at 50 GHz;
  with decay, S ≈ 2.5 (Ω/2π=50 GHz, 10 MHz RF) — `w2/results_atomic_U235.json`, script `w2/atomic_u235.py`.
  Earlier wrong-assignment results (371.28 MHz = U-233; −68.3457 MHz = ⁵K₅) are **withdrawn**
  (LIT-006/LIT-011 SUPERSEDED; issues #24/#27/#30 closed on the primary PDF transcription).
- **Isotope selectivity (²³³U vs ²³⁵U, measured Gangrsky A/B, τ=232 ns):** at the Om50GHz variant's
  ²³⁵U-optimal RF area, Pm(U-235)=0.7298 vs Pm(U-233)=0.7309 → **S₂₃₅/₂₃₃ = 0.999** — no significant
  isotope selectivity in this tested variant. **Scope:** this bounds only the Om50GHz variant of W2
  (same optical/RF sequence, measured constants, decay at τ=232 ns); it does NOT rule out other
  variants/parameters, other mechanisms, or the W2 concept in general. **Two different "S" values
  circulate — not a contradiction:** S≈2.5 in `results_atomic_U235.json` is the *spin contrast*
  Pm(I>0)/Pm(I=0) within ²³⁵U; S=0.999 is the *isotope contrast* Pm(²³⁵U)/Pm(²³³U) at the same τ.
  Cross-check: Pm(U-235)=0.7298 ≈ Pm(I>0)=0.729849 of the atomic run — consistent.

### W3 (cw broadband CPT dark-state pumping) — `w3/`, frozen at `5018ed2`
- For ng > nm (Jg > Jm), I > 0 is pumped into dark states: Pm(I>0) ~ 1e-10, Pm(I=0) = 0.5 →
  S_ss ≈ 5.2–6.5×10⁹; for ng = nm, S_ss = 1 — `w3/results_w3.json`, `w3/README.md`.
  **Model output at demonstration inputs** (Ω/2π = 50 GHz, Γ = 10⁻³/ns — both MODEL_ASSUMPTION,
  `w3/EVIDENCE_LEDGER.csv` W3L-004/005), not a measurement, no real atom attached.
- **Stage-4 independent assessment (issue #46, `w3/SCIENCE_ASSESSMENT.md`):** steady-state Lindblad
  model computed correctly (validator 17/17, manifest PASS); dark-state suppression is real
  *within the model* (linear-algebra mechanism, Pm(I>0) at the numerical floor); but no carrier,
  no absolute transition strength, no measured branching, no time-dependent separation dynamics,
  and isotope shift is not scanned — so W3 is a mechanism-level model output, not physical evidence.

## 2. Which results are repeatable and numerically trustworthy

- **Code verification (ROADMAP level 1): substantially complete.** `test_w2.py` 15/15,
  `test_compare.py` 6/6, `test_validate_ledger.py` selftest, `test_pipeline_integrity.py` 8/8,
  `w3/test_w3.py` 17/17 — all fast, deterministic, no sims.
- **Solver verification:** Lindblad benchmark vs analytic two-level solution dev < 5e-10,
  driven Bloch steady state 4e-8, full-state convergence 3.9e-10 — `w2/lifetime_validation/benchmark_results.json`,
  `w2/LINDblad_AUDIT.md`.
- **Reproducibility:** FULL audit PASS at pinned SHA `619c3c2` on ATX (8/8 scripts, 5/5 JSON;
  4 bit-identical, `benchmark_results.json` within numeric tolerance — the two claims are kept
  distinct in the manifest) — `w2/reproducibility/last_audit_manifest.json`. FAST gate PASS at
  `5018ed2`/`c753090` (2 s, incl. W3 checks; FAST is explicitly NOT full reproducibility).
- **Integrity tooling now present:** read-only validators (`check_results*.py`), atomic safe JSON
  writes (`w2/pipeline_utils.py::safe_dump_json`), variant-alignment checks, evidence-ledger
  validation, per-segment solver progress, incremental checkpoints.
- **Caveat found during this work:** before commit `cb85d29`, long RF segments OOM-killed ATX
  workers (kernel log 2027-01-01 00:32) because `solve_ivp` stored every accepted step; fixed with
  `t_eval=[T]` (verified bit-identical endpoint). Any decay result produced before this fix on long
  segments is suspect; the committed JSONs predate long-segment runs and are unaffected, but
  FULL audits of `619c3c2` ran on ATX and passed — the OOM appeared only in the isotope-selectivity
  scan at 50 GHz RF-area ~5.

## 3. Physical assumptions without sufficient justification

Shared by W2 and W3 (agreement between them is **not** independent confirmation — see §4):
- Single (J_g, J_m) pair, stretched σ⁺ initial state, unpolarized nuclear spin — `w2/ASSUMPTIONS.md` A1–A3.
- Dipole normalized to max element; **no absolute Einstein A / transition strength** (#26 open) —
  `w2/SPECTROSCOPIC_MODEL_SCOPE.md`.
- Decay: single m→g manifold, Γ = 1/τ, branching |c|² assumed; real branching unknown (#28 open) —
  A12, `w2/lifetime_validation/BRANCHING_DATA.md`.
- No quadrupole B term in the W2 Hamiltonian path used for the abstract scans (B is implemented via
  `hq()` and used in the atomic-U run with measured B; coverage of other levels unmeasured, #25 open).
- No collisions, Zeeman, multi-level manifolds; ideal separation step for xp (A13–A14).
- **No carrier identified:** UF₆ excluded (closed-shell 5f⁰); MISS-001/MISS-004 in the ledger. The
  17.2 ns τ is a FeH TDA computation (CALC-001), 1 µs is arbitrary; the only measured candidate τ is
  232±25 ns for ⁷M₇ U I (LIT-016) — but #6 remains OPEN: no candidate satisfying all W2 requirements
  simultaneously (`w2/lifetime_validation/LITERATURE_REVIEW.md` conclusion).
- W3-specific: demonstration inputs only; steady state assumes cw drive forever and a pumpable decay
  channel — `w3/LIMITATIONS.md`.

## 4. Shared assumptions — why cross-variant agreement is not independent evidence

Shared code is only partial: the F-only paths (W2 `rf_assisted.py`, W3 `cpt_steady.py`) use
`sim2605/sim.py` (F_range, 6j couplings, c_rms-normalized drive); the full-M W1
(`w1/full_M_model.py`) and full-M W2 (`w2/robustness_w2.py`) are **separate implementations**
with their own Hamiltonians (uncoupled M⊗m_I basis, CG dipoles). What IS shared across variants:
abstract (J_g,J_m,I) systems, normalized couplings (no absolute strengths), |c|² branching,
single-channel decay, "I=0 vs I>0" contrast. W3's S_ss ~ 1e9 and W2's S ~ 2.5–4.7e4 come from
**different mechanisms** (CPT dark states vs RF-phase rotation) but overlapping assumptions;
agreement corroborates the assumptions' consequences, not the physics.

## 5. Model predictions vs independently validated findings

- **Independently validated (external):** only the literature inputs — hyperfine constants and
  lifetimes in `w2/lifetime_validation/EVIDENCE_LEDGER.csv` (LIT-013/014/015/016/017/019 MEASUREMENT,
  transcribed from primary sources; #24/#30 closed). Everything in `results_*.json` is **model output**.
- **Proven within the model — W1/W2:** the I=0 dark channel (algebraic, exact at δ=0),
  unitarity/trace/PSD of the W2 Liouvillian (tested to ~1e-16), W2 solver accuracy vs analytic
  benchmark (< 5e-10), parallel==serial scan, reproducibility audits (FAST PASS; FULL PASS at
  `619c3c2`). W1: code-vs-docs audit #45 PASS, main-system tests 6/6.
- **Proven within the model — W3 (only after issue #48 diagnostics):** steady-state residual,
  Hermiticity/PSD, dark-state stationarity, transpose-invariance of Pm/S_ss, and convergence of
  the dynamics to the stationary point (slow, ~10⁶ ns at demo Γ). Before #48, W3 had only
  schema/import-safety checks — now covered by `test_steady_state_diagnostics.py` (6/6).
- **Not validated:** any claim about a real atom/molecule, any S or xp value as a physical prediction.

## 6. Strongest unresolved objections

1. **No physical carrier and no suitable measured state:** the only measured τ candidate (232 ns,
   ⁷M₇ U I) gives S ≈ 2.5 at 10 MHz RF — far below the abstract-model numbers, because the RF π
   (50 ns) is not ≪ τ_m. Needs ≳100 MHz RF or τ ≫ 232 ns; no such state established (#6 OPEN).
2. **Absolute transition strength missing** (#26): dipole is normalized, so real pulse energy/time
   scaling is unknown; xp (enrichment) is conditional on an ideal separation step.
3. **Branching/quenching unknown** (#28): the single-channel decay assumption directly sets the
   decay-limited Pm(I=0).
4. **Hyperfine coverage incomplete** (#25): B measured only for 5L6/7M7 of U-235 (and 233U);
   other levels unknown.
5. **Doppler/polarization/collisions** are model assumptions (A2, A10, A13), not demonstrated.
6. **Documentation drift risk** remains (#29 OPEN): several docs still describe historical states.

## 7. Single most important next research question

**Does there exist a real atomic/molecular level with simultaneously (a) measured hyperfine
constants, (b) a strong optical g→m line with known absolute strength, and (c) τ_m ≫ t_RF
(at achievable RF frequency) — i.e. can the W2 requirement ledger be closed with measurements
rather than assumptions?** The isotope-selectivity run (233U vs 235U on measured
Gangrsky constants) directly informs this: at Om50GHz it gives **S₂₃₅/₂₃₃ = 0.999**, i.e. the measured
hyperfine *contrast* between ²³³U and ²³⁵U does **not** survive into selectivity in that variant at the
realistic τ = 232 ns. OmA10 gives **S₂₃₅/₂₃₃ = 1.174** — a 17% model-level ratio contrast, not
  evidence of physical selectivity and not assessed for significance (no uncertainty attached).
  Until (a)–(c) hold for one carrier,
all S/xp numbers remain model-internal.

---

## Stage 5 — isotope phenomena map

See **`ISOTOPE_PHENOMENA.md`** (issue #47): all isotope-specific facts split into
LITERATURE (ledger IDs, U I vs U III ion stage kept separate), MODEL (per variant, with commit
and #43/#45/#46 caveats — incl. sel7 S=0.999/1.174), and MISSING. Reading rules: only literature
rows are physical data; model numbers always carry variant+commit+caveat; cross-variant agreement
corroborates code, not physics (shared `sim2605` assumptions); device-level details stay under
the EU 2021/821 gate.

## Appendix: inventory of evidence artifacts

| Artifact | Class | Status |
|---|---|---|
| `w2/results_w2.json` | HISTORICAL F-only scalar | kept for history |
| `w2/results_w2_fullM.json` | CURRENT full-M abstract model outputs | audit PASS at `619c3c2` |
| `w2/results_atomic_U235.json` | atomic-U on measured A/B, τ=232 ns | current; S≈2.5 at 50 GHz/10 MHz RF |
| `w2/results_isotope_selectivity.json` | 233U/235U contrast on measured A/B, τ=232 ns | **DONE (sel7, executed at `cb85d29` on ATX)**: S=0.999 (Om50GHz), S=1.174 (OmA10); #43 caveat applies |
| `w2/results_test_w2.json`, `w2/lifetime_validation/benchmark_results.json` | test/benchmark evidence | PASS |
| `w3/results_w3.json` | W3 model output, demo inputs | frozen at `5018ed2`, validator PASS |
| `w2/lifetime_validation/EVIDENCE_LEDGER.csv` | literature/assumption ledger | validated; LIT-006/011/012 superseded rows kept |
| `w2/reproducibility/last_audit_manifest.json` | FULL audit `619c3c2` | PASS |
