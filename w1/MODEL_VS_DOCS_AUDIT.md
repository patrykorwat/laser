# W1 — independent audit: code vs documentation (stage 3)

**Date:** 2027-01-01. **Scope:** all of `w1/` (scripts + `results_*.json`) vs `w1/README.md`,
`w1/VALIDATION.md`, `w1/MODEL_VALIDITY_AUDIT.md`, `w1/DEVICE_BUILD.md`, and the frozen
`sim2605/sim.py`. Read-only: no simulations, no code or result changes. W1 is assessed **on its own** —
nothing is inferred from the W2 finding (#43) or W3.

Verdicts: **MATCH** / **NUANCE** / **MISMATCH** / **OBSERVATION** (not a doc error, but worth recording).

## 1. Hamiltonian

| Claim (doc) | Code | Verdict |
|---|---|---|
| F-only scalar model: `H_drive = (Ω/2)·V`, V from 6j couplings normalized by c_rms (`sim2605/sim.py`) | `sim.py:44-59` — exactly that | **MATCH** (frozen upstream file) |
| Full M-resolved: uncoupled \|J M⟩⊗\|I mI⟩, H = (Ω/2)D_q + A_J(J·I), CG dipole (`full_M_model.py` docstring) | `full_M_model.py:21-66` — exactly that; B via `hq()` only when requested (`robustness.py:31`) | **MATCH** |
| H_hfs ON during the pulse at finite Ω | `single_pulse.py::Pm_single_full`, `full_M_model.py::run`, `slow_pulse_decay.py` all include Hf in U/Lindblad | **MATCH** |
| Zeeman: g_g=1.0, g_m=1.2 assumed, 1.4 MHz/G per unit g | `robustness.py:33-36` — assumption flagged in code | **MATCH** (assumption documented) |

## 2. Operators

| Claim | Code | Verdict |
|---|---|---|
| Dipole = CG matrix elements, stretched coupling normalized to c_ref=1 | `full_M_model.py:37-47`; `robustness.py:27` | **MATCH** |
| Polarization impurity: total intensity fraction fr, amplitude √(fr/2) per extra component | `robustness.py:29-30` — matches VALIDATION.md "conventions fixed" note | **MATCH** |
| Quadrupole B_m = 1.5·B_g (model assumption, not computed) | `robustness.py:31-32`, `quadrupole.py` — documented as assumption | **MATCH** |

## 3. Evolution / sequence

| Claim | Code | Verdict |
|---|---|---|
| Single broadband 2π pulse, no echo, no dark interval | `single_pulse.py`: one U = expm(−i(area/2)V) or with Hf; no echo term | **MATCH** |
| Gaussian pulse of same area (envelope exp(−(t−T/2)²/2s²), T=8s) | `robustness.py:52-55` | **MATCH** |
| Slow pulse + decay during pulse, exact expm when τ=None | `slow_pulse_decay.py:49-56` | **MATCH** |
| W1 has no RF segment — issue #43 (time-independent RF coupling) does **not** apply to W1's optical drive; the optical pulse is a rotating-frame detuning model (δ in Hf), which is the standard RWA representation | `robustness.py:38` (`Hf − 2πδ·Pm`) | **OBSERVATION**: no analogous carrier/frame ambiguity found in W1's optical pulse; the detuning term is explicit |

## 4. Isotope shifts

| Claim | Code | Verdict |
|---|---|---|
| "Isotope shift, laser on I=0 line" row in robustness budget | `robustness.py:98-104`: generic detuning scan D ∈ {0, 0.03, 0.1, 0.3, 1.0} GHz — **no measured isotope-shift value attached in W1** | **MATCH** (classified correctly as a model parameter; the 9.21 GHz U III 591.313 nm value lives only in the W2 ledger, #26 — not mixed) |
| cooling_combined excludes isotope shift | `cooling_combined.py:3` docstring says so explicitly | **MATCH** |

## 5. Decoherence

| Claim | Code | Verdict |
|---|---|---|
| Collisions: dephasing at rate γ via L = √(2γ)·P_m | `robustness.py:43-45` — convention documented in VALIDATION.md | **MATCH** (phenomenological model, flagged) |
| Extra dark decay branch η: trace-decreasing loss | `robustness.py:40` (`Gam += eta_loss*G*Pm`, no recycling L) — documented | **MATCH** |
| Spontaneous decay L_q = √Γ d_qᵀ⊗1, q∈{−1,0,1} | `slow_pulse_decay.py:36-39`, same as W2 | **MATCH** |
| Physicality checks (trace/Hermiticity/PSD) | `slow_pulse_decay.py:diag`, `test_main_system.py` (6/6, `results_test_main.json`) | **MATCH** |

## 6. Results vs code/commits

- All 11 `results_*.json` top-level keys correspond to the writing script's `R[...]` keys (checked
  mechanically). F-only artifacts (`results_single/separation/mol`) vs full-M (`results_fullM/msub/
  separation_fullM/slow/robust/cooling/quad*`) are **labeled consistently** in README/VALIDATION/
  MODEL_VALIDITY_AUDIT, with F-only marked HISTORICAL/superseded for ps-pulse claims.
- **OBSERVATION:** W1 scripts still write with plain `json.dump(open(...,"w"))` (e.g.
  `m_sublevel.py:76`, `slow_pulse_decay.py:79`) — not yet migrated to the atomic `safe_dump_json`
  introduced for W2 in `a766699`. No corruption observed; flagged for a future (non-audit) change.

## 7. Evidence classes (math vs independent confirmation)

- `MODEL_VALIDITY_AUDIT.md` already separates *computed here* / *confirmed by experiment or
  literature* / *pure model assumption* per number — and refutes the ps-broadband claim at full-M
  level ("zero selectivity in the impulsive limit"). VALIDATION.md thesis table matches the code.
- Confirmed-by-literature entries in W1 are only structural (FeH ground state X⁴Δ₇/₂, H-atom
  calibration check) — no experimental selectivity/purity confirmation exists. Consistent with docs.
- **OBSERVATION:** `DEVICE_BUILD.md` contains device-level outline; per the export-control gate
  (EU 2021/821, see `w2/TECHNICAL_FEASIBILITY.md` policy) it must stay out of any public release
  without formal review — flagged for stage 5 (publication map), not changed here.

## Bottom line for W1

- W1's code matches its documentation, including the honest refutation of the F-only ps-pulse numbers
  in the full-M model. No analog of the W2 #43 issue was found in W1's optical-pulse evolution.
- W1's selectivity survives only in the ns hyperfine-resolved regime with a stretched σ⁺ state, and is
  decay/perturbation limited (baseline xp 58.8% at τ=1 µs, collapsing at 300 K Doppler, collisions,
  polarization impurity). All in-model; no experimental confirmation.
- The two model layers (F-only vs full-M) are kept separate in docs — unlike W2's two implementations,
  here the divergence is documented rather than hidden.
