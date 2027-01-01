# W2 — audit: code vs documentation (mathematical consistency)

**Date:** 2027-01-01. **Scope:** `w2/robustness_w2.py`, `w2/rf_assisted.py`, `w2/atomic_u235.py`
vs `w2/THEORY.md`, `w2/README.md`, `w2/ASSUMPTIONS.md`, `w2/HAMILTONIAN_AUDIT.md`,
`w2/LINDblad_AUDIT.md`, `w2/SPECTROSCOPIC_MODEL_SCOPE.md`, `w2/TECHNICAL_FEASIBILITY.md`.
Read-only audit: no code changed, no simulations run. W1 and W3 are **separate audits** (stages 3–4);
no cross-variant assumptions are made here. Related: issue #43 (time-independent RF coupling).

Verdicts: **MATCH** (code implements the documented math) / **MISMATCH** / **NUANCE** (true but needs
the stated qualification) / **STALE DOC** (doc outdated vs code).

## Claim-by-claim table

| # | Documented claim (source) | Code (location) | Verdict |
|---|---|---|---|
| 1 | Sequence: optical π → RF on m-manifold I_x → optical π same phase, no dark interval (`THEORY.md` §1, README) | `robustness_w2.py::W2.run`: `U1 @ URF @ U1`, no free-evolution step | **MATCH** (full-M) |
| 2 | Same in the F-only model (`rf_assisted.py`) | `rf_assisted.py::Pm_W2`: `U = U1 @ URF @ Utau @ U1` — `Utau = expm(-i Hf tau_ns)` is a free-evolution interval scanned over τ ∈ {0, 0.5, 2} ns | **MISMATCH** (historical F-only model has a dark interval; README's "no dark interval" describes only the full-M path) |
| 3 | RF segment Hamiltonian `½Ω_RF·I_x^(m) + H_hfs` (`THEORY.md` §1) | `robustness_w2.py`: `H_rf = 0.5*Om_rf*self.Hrf + self.Hf` (Hf included) | **MATCH** (full-M) |
| 4 | Same for F-only model | `rf_assisted.py`: `URF = expm(-i (rf_area/2) Hrf)` — **Hf NOT included** during RF | **MISMATCH** (F-only RF evolution omits hyperfine; the two W2 implementations differ here) |
| 5 | "Resonant RF drive on ΔF=±1" (README/THEORY wording) | Both scripts use a **time-independent** coupling for the whole `t_rf` (unit-rms `I_x` full-M; 6j ΔF matrix F-basis). No carrier, no rotating-frame detuning term | **MISMATCH** — this is issue #43; results are the static-coupling model, not resonant RF |
| 6 | I=0 dark channel: U_RF = 1, Pm(I=0) = 0 "exactly, for any RF parameters" (`THEORY.md` §2) | At δ=0: `Hrf`=0 (I_x of spin-0) and `Hf`=0 ⇒ URF=I, exact 0 (tested) | **NUANCE**: exact only at zero detuning; with Doppler δ≠0, `Hf=-2πδ·Pm` makes URF≠1 and Pm(I=0)≈1.7e-5 (README states this correctly; THEORY's "independent of all RF parameters" should be read at δ=0) |
| 7 | Optical dipole normalized to max element (`SPECTROSCOPIC_MODEL_SCOPE.md`) | `robustness_w2.py`: `D = kron(d1/c, eye(nI))`, c = max element; absolute strength not modeled (#26) | **MATCH** |
| 8 | Quadrupole B term "absent from hfs()" (`SPECTROSCOPIC_MODEL_SCOPE.md`) | `robustness_w2.py::W2.__init__`: `hfs(...) + (hq(...) if Bg/Bm else 0)`; `atomic_u235.py` passes measured B | **STALE DOC** — B **is** implemented via `hq()` when Bg/Bm are given (TECHNICAL_FEASIBILITY.md states this correctly; #25 remains only about *unmeasured* levels) |
| 9 | Decay scopes: `W2.run(with_decay=True)` = RF segment only; `run_full_lindblad()` = all 3 segments (docstring, `LINDblad_AUDIT.md`) | Code matches both; `results_w2_fullM.json::decay_all_segments` compares them | **MATCH** |
| 10 | Lindblad form: `L_q = √Γ kron(d_q^T, I)` restricted m→g, q∈{-1,0,1} (`LINDblad_AUDIT.md`) | Identical construction in `W2.run` and `run_full_lindblad`; closure ΣL†L = Γ·Pm tested to 1.4e-17 | **MATCH** |
| 11 | Solver DOP853 rtol=1e-9, atol=1e-11; benchmark vs analytic two-level dev < 5e-10 | `benchmark_lindblad.py` all PASS; `cb85d29` adds `t_eval=[T]` (endpoint-only storage; verified bit-identical endpoint, max diff 0.0) | **MATCH** (memory fix is numerics-neutral) |
| 12 | Basis: "full M-resolved" full-M model vs F-only scalar | `robustness_w2.py`: uncoupled \|J,M⟩⊗\|I,m_I⟩, ng=(2Jg+1)(2I+1); `rf_assisted.py`/`sim2605`: F-basis, ng=2·min(J,I)+1 | **NUANCE** — different basis conventions and different ng/nm than sim.System; README does not say this; numbers from the two scripts are not directly comparable |
| 13 | RF π at 10 MHz = 50 ns (README, corrected) | `_RF["om2pi"]=0.010` GHz ⇒ t_pi = 1/(2·0.01) = 50 ns; but the inline comment says "100 ns" | **STALE COMMENT** in code (line ~42); README is right |
| 14 | Doppler: σ_D = 0.163 GHz, 300 K, GH quadrature (`doppler_avg`, 9 nodes) | matches A10; `doppler_avg` rebuilds W2 with δ=sD·x, Ω=50 GHz fixed | **MATCH** |
| 15 | xp = S·XF/((S−1)XF+1), XF=0.007, ideal separation step | code matches; A14 marks the separation step as assumption | **MATCH** (conditional in-model number, as documented) |
| 16 | atomic-U run uses measured A/B and τ=232 ns, dipole normalized, 591.5 nm as metadata | `atomic_u235.py` params + `results_atomic_U235.json` sources; Am scanned over [−0.18, −0.17039, −0.16] GHz | **MATCH** (#26: no absolute A-coefficient; #25: only measured levels) |
| 17 | Parallel scan equals serial scan, first-maximum tie rule | `pool.map` order-preserving; `max(..., key=...)`; `--serial` flag; `parallel_scan_equals_serial` test | **MATCH** (tested) |
| 18 | Results written only by their own script, atomic safe writes | all W2 writers use `pipeline_utils.safe_dump_json` since `a766699` | **MATCH** |

## What this audit establishes / does not establish

- **Established:** the code implements a *time-independent RF-coupling* sequence π–RF–π (full-M with
  Hf during RF; F-only without Hf during RF and with a short free interval). The I=0 dark channel,
  Lindblad form, dipole normalization, solver settings and write paths match their docs (items 6, 8,
  12, 13 are the qualifications/stale spots).
- **Not established:** that the implemented model equals a *resonant* RF drive (issue #43, open);
  any physical carrier; absolute transition strengths (#26); branching (#28). W1 and W3 are audited
  separately — nothing here transfers to them.

## Doc fixes queued (terminology only, no results touched)

- `SPECTROSCOPIC_MODEL_SCOPE.md`: B-term "absent" → "implemented via `hq()` when Bg/Bm provided;
  unmeasured levels remain open (#25)".
- `robustness_w2.py` line ~42 comment: 100 ns → 50 ns.
- `THEORY.md` §2: add "(at zero detuning; with Doppler δ≠0 the I=0 residual is ~(δ/Ω)², see README)".
- README: note the F-only `rf_assisted.py` differs (Hf off during RF, short free interval) and is
  historical (`VALIDATION_BASELINE.md` already classifies `results_w2.json` as HISTORICAL).
