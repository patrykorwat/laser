# W3 — independent scientific assessment (stage 4)

**Date:** 2027-01-01. **Baseline:** `5018ed2` (engineering issues #34–#42 closed; frozen).
Assessed independently of W2 (#43) and W1 (#45) — no status is inherited from them.
Read-only: no simulations run; checks executed: `test_w3.py` 17/17 PASS, `check_results.py` PASS,
`check_manifest.py` PASS.

## 1. What the model actually computes

`cpt_steady.py` builds the Lindblad **steady state** (not a pulse sequence) of an F-basis
`sim2605.sim.System`: cw drive `H = π·Ω_GHz·V` (all 6j channels in phase, V normalized by c_rms)
plus decay m→g with jump operators `L = √(Γ·w)·|g_i⟩⟨m_j|`, branching `w = C²_ij/Σ_i C²_ij`
(column-normalized |c|²). Steady state via `lstsq` on the Liouvillian with a trace constraint.
Inputs are demonstration values: Ω/2π = 50 GHz, Γ = 10⁻³/ns (τ = 1 µs), five abstract
(Jg,Jm,I) systems (`EVIDENCE_LEDGER.csv` W3L-004/005/007).

## 2. What is mathematically solid

- **Dark-state mechanism is linear algebra, and the code reflects it:** for ng > nm the kernel of
  Cᵀ is nonempty (I > 0); the steady state puts I > 0 population into it. The numerics confirm:
  Pm(I>0) ≈ 7.6e-11 / 9.7e-11 for (5,4,9/2), (3,2,5/2); Pm(I=0) = 0.5 (saturated two-level);
  S_ss = 6.5e9 / 5.2e9. For ng = nm: S_ss = 1 (`results_w3.json`).
- **The tiny Pm(I>0) is a numerical floor, not a physical measurement** — already flagged in
  `LIMITATIONS.md`; S_ss ~ 1e9–1e11 should be read as "suppressed to solver precision", and the
  exact steady-state dark-state condition is the meaningful statement.
- Schema/integrity: read-only validator PASS; manifest with SHA-256 PASS; import-safe module
  (no side effects); baseline hashes in `BASELINE.md`; FAST CI runs the W3 checks without
  executing the model.

## 3. What is assumed, not established

- No real atom, transition, or absolute dipole strength: systems and rates are demonstration
  inputs; V is c_rms-normalized (no Einstein A) — same class of limitation as W2 #26, assessed
  here independently.
- Branching |c|² per column is a model assumption (W3L-006); real branching unknown (#28 analog).
- Steady state presupposes cw pumping forever and a decay channel fast enough to pump
  (Γ ≳ kHz–MHz); the separation step must act within τ_m — none of this is modeled.
- Isotope selectivity is **not** what W3 computes: the contrast is I=0 vs I>0 dark states; an
  isotope shift would enter only as a detuning of the drive, which is not scanned here — unknown.
- W3 uses the `sim2605` F-basis machinery directly; the full-M W1 (`w1/full_M_model.py`) and full-M W2
  (`w2/robustness_w2.py`) are separate implementations — shared *assumptions* (abstract systems,
  normalized couplings), not shared code, across variants; agreement would corroborate the
  assumptions' consequences, not the physics.

## 4. Reproducibility status

- Artifact frozen with SHA-256 (`BASELINE.md`, `results_w3.manifest.json`); historical provenance
  (commit/env of the original run) honestly marked `unknown`.
- FAST audit (ATX, `daae1f9`): PASS incl. W3 checks. FULL re-run happens only at frozen
  milestones; W3 model is never run in CI.

## 5. Steady-state solution and its validation (issue #48 — now executed)

`steady_state()` solves the Liouvillian system `Lv·vec(ρ)=0` plus one trace row via
`np.linalg.lstsq` **without an initial state**; when dark states exist (ng > nm, I > 0) the
stationary subspace can be multidimensional and `lstsq` returns the minimum-norm solution.
After the #48 diagnostics (`test_steady_state_diagnostics.py`, 6/6 PASS, wired into FAST CI):

- **Vectorization fixed:** the superoperator uses column-major vec convention, so the solution
  is now reshaped with `order="F"` (`cpt_steady.py`). Previously C-order gave the transpose.
  Pm/S_ss are transpose-invariant (diagonal projector), so **no reported number changed**;
  the committed `results_w3.json` is untouched (SHA-256 `a81356dd…` matches `BASELINE.md`).
- **Validated on the returned production ρ:** residual ‖L·vec(ρ)‖ < 1e-8, trace = 1, Hermitian,
  PSD (min eig > −1e-8).
- **Dark states are exactly stationary:** for ng>nm, I>0, every pure dark state from ker(Cᵀ)
  satisfies ‖L·vec(ρ_dark)‖ ≈ 8e-14. (The SVD nullity of Lv is printed as diagnostic only.)
- **Dynamical convergence demonstrated:** from the physical initial state, Pm(t) converges to the
  stationary value by t ≈ 10⁶ ns (e.g. (3,2,5/2): 0.34 → 1.9e-1 → 1.6e-4 → 4.8e-11 at
  t = 10³…10⁶ ns). Convergence is slow because the CPT pumping rate ≪ Γ at the demo inputs.
- **Cross-environment caveat (important):** dark-state rows have Pm(I>0) at the lstsq numerical
  floor (~1e-10), which is LAPACK-environment-dependent (ATX regenerated −8.9e-11 where the
  committed file has +7.64e-11), so S_ss = Pm_I0/max(Pm_Ipos, 1e-12) for those rows varies by
  orders of magnitude across machines. **Robust statement: Pm(I>0) is suppressed below ~1e-9**;
  the exact S_ss digits for dark-state rows are not portable and must not be quoted.

## 6. Verdict

W3 is a **validated steady-state model computation**: the CPT dark-state mechanism for ng>nm is
mathematically real (kernel of Cᵀ), dark states are exactly stationary, the dynamics converge to
the stationary point (slowly at demo Γ), and the returned ρ passes residual/Hermiticity/PSD
checks. The robust quantitative claim is *suppression of Pm(I>0) below ~1e-9* — the large S_ss
digits are non-portable numerical ratios, not stable predictions. Nothing here is evidence about
a physical system: no carrier, no absolute transition strength, no measured branching, no
isotope-shift scan, no separation dynamics.

## 7. What would change the verdict (evidence gaps, no instructions)

- a real transition with measured hyperfine constants and absolute strength for a ng>nm system;
- measured branching ratios and a measured τ_m for the m state;
- a modeled (not just steady-state) pumping + separation timeline.
All currently `unknown` in `EVIDENCE_LEDGER.csv`.
