# W2 — theoretical definition and validation criteria

**License:** CC BY 4.0 ([../LICENSES.md](../LICENSES.md)). This document defines W2 as an
independent hypothesis. It deliberately does **not** import quantum numbers, lifetimes,
transition strengths or purity targets from W1; where a number is shared it is listed
as a model input, not as a result.

> **MODEL STATUS (issue #43, 2027-01-01):** both W2 implementations (`robustness_w2.py` full-M
> and `rf_assisted.py` F-basis) use a **time-independent RF coupling representation** during the
> RF segment: in `robustness_w2.py`, `H = ½Ω_RF·H_rf + H_f` with `H_rf` = unit-rms-normalized
> `I_x` on the m-block, used identically in `expm()` (unitary) and in the Lindblad RHS; in
> `rf_assisted.py` the coupling is a separate time-independent F-basis matrix built from 6j symbols.
> The two representations differ mathematically. There is no explicit RF carrier / time-dependent field / RF rotating-frame
> detuning term. A resonant drive is representable as a time-independent H only in a properly chosen
> rotating frame with detuning terms — no such transformation is documented here. Therefore
> **all numerical results are solutions of the time-independent RF-coupling model**; they are
> not evidence for a resonant-RF mechanism. The I=0 identity below remains exact *within this
> model*. See issue #43 before interpreting any S/xp number physically.

## 1. Mechanism (definition)

Sequence on an abstract atom/molecule with electronic angular momenta J_g (ground) and
J_m (excited) and nuclear spin I:

1. **Optical π pulse**, broadband or hyperfine-resolved, coupling g ↔ m (σ⁺, stretched
   scheme in the full-M model).
2. **RF pulse** acting **only inside the excited manifold m**, on the nuclear-spin operator
   (Δm_I = ±1, i.e. ΔF = ±1 hyperfine transitions within m). For I = 0 the operator is
   identically zero: **U_RF = 1 exactly, for any RF area, frequency or phase.**
3. **Second optical π pulse with the SAME phase** as the first (no time reversal, no
   dark interval between the optical pulses).

Hamiltonian during the sequence (GHz units):

```
H(t) = ½·Ω_opt(t)·D + H_hfs + Ω_RF(t)·I_x^(m)
```

where D is the electronic dipole operator (q = +1), H_hfs = 2π[A_g J_g·I (g-block) +
A_m J_m·I (m-block)] and I_x^(m) is I_x projected onto the m-block.

## 2. Analytic anchor (model-independent)

For **I = 0**: H_hfs = 0 and I_x^(m) = 0, so the RF step is the identity and the two
optical pulses are the same unitary U₁. A π pulse on a two-level channel satisfies
U₁² = −1, hence the final m-population is **Pm(I=0) = 0 exactly** (at zero detuning; with a
  Doppler detuning δ ≠ 0 the residual is ~(δ/Ω)² — see README doppler_300K), independent of all
RF parameters. This is an algebraic identity, not a numerical result; it holds in the
scalar model and in the full M-resolved stretched model (verified numerically to
machine precision, see `test_w2.py` and `results_w2_fullM.json`).

For **I > 0** the RF pulse rotates the hyperfine substructure inside m, so the second
optical π does not return the population to g: Pm(I>0) > 0 at suitable RF area.

This — the exact dark channel of the RF step for I = 0 — is the **entire physical
justification** of W2. It is independent of W1's 2π-pulse argument.

## 3. Model hierarchy (which number to trust)

| Model | Code | Status |
|---|---|---|
| Scalar F-only (`sim2605.sim.System`, c_rms normalization) | `rf_assisted.py` → `results_w2.json` | **Historical / reduced.** Gives Pm(I>0) up to 0.65, but at broadband Ω the full-M model gives Pm(I>0) ≈ 0 — the F-only value is a normalization artefact there. |
| Full M-resolved, unitary (stretched σ⁺) | `robustness_w2.py` (a) → `results_w2_fullM.json` | Authoritative for the mechanism. |
| Full M-resolved + Lindblad decay during RF | `robustness_w2.py` (b) | Authoritative for lifetimes. |
| Full M + Doppler average (GH quadrature) | `robustness_w2.py` (c) | Authoritative for beam temperature. |

## 4. Current full-M results (all model inputs, abstract systems — no real molecule)

| Condition | Result | Source |
|---|---|---|
**Corrected after the RF-operator bug fix** (`spin_ops(I)[0]` is J_z, not I_x; the first
full-M run simulated phase shifts instead of Δm_I transitions — commit 253f6bf results are
superseded by the corrected `results_w2_fullM.json`):

| Condition | Result | Source |
|---|---|---|
| Unitary, Ω/2π = 50 GHz (t_pi = π/Ω = 10 ps) | Pm(I>0) = 0.74–0.95; **Pm(I=0) = 0 exact** — works broadband with I_x | `unitary_scan_Om50GHz` |
| Unitary, Ω/A_g = 10 (t_pi = π/Ω = 1.67 ns at A_g = 30 MHz) | Pm(I>0) = 0.81 (4,5,7/2), 0.95 (1,2,1/2), 0.74 (1,2,8.5); Pm(I=0) = 0 exact | `unitary_scan_OmA10` |
| Doppler 300 K (σ_D = 0.163 GHz), broadband | Pm(I>0) = 0.79, Pm(I=0) = 1.7e-5 (detuning residual ~(δ/Ω)²) → S = 4.7e4, xp = 99.7% in-model — Doppler NOT a killer at broadband | `doppler_300K*` |
| Decay during RF π (10 MHz → **50 ns**), τ_m = 17.2 ns | Pm(I=0) = **0.98** — selectivity destroyed | `decay_during_RF` |
| Decay during RF π at 100 MHz (10 ns), τ_m = 17.2 ns | Pm(I=0) = 0.33 — still destroyed | `decay_RF100MHz` |
| Decay, τ_m = 1 µs | Pm(I=0) = 6.8e-5, Pm(I>0) = 0.79 (10 MHz) / 0.62 (100 MHz) | `decay_during_RF`, `decay_RF100MHz` |

## 5. Validation criteria for W2 (agreed before judging simulations)

| Area | Criterion | Status |
|---|---|---|
| Physical mechanism | Exact dark RF channel for I=0 (algebraic identity) | **Met** (analytic + numeric) |
| Mathematical model | Full Hamiltonian above; F-only demoted to historical | Met in `robustness_w2.py` |
| Implementation | Analytic tests + unitarity/trace tests | `test_w2.py` (this commit) |
| Material data | Real molecule, spectrum, A constants, τ_m | **Open (P2)** — no carrier identified; UF₆ excluded (closed-shell) |
| Perturbations | Combined (not one-at-a-time) run incl. isotope shift | **Open** — W2 has Doppler + decay-during-RF only |
| Efficiency | Selectivity S, purity xp, **and yield reported separately** | Partial — yield collapse at Doppler/decay documented |
| Reproducibility | Code + JSON + pinned env | Code + JSON committed; env pinning open |

## 5a. Parameter semantics (issue #8)

`rf_area` is a **dimensionless abstract control scale**: the RF operator is normalized to
unit rms, so `rf_area` = Ω_RF·t_RF in those normalized units. It is **not** a physically
calibrated pulse (no real RF coupling strength is known — no carrier molecule). The same
applies to Ω, A_g, A_m, σ_D: all model inputs.

## 5b. Initial-state assumptions (issue #9)

The full-M model assumes a **stretched electronic state** (M = +J_g) with **unpolarized
nuclear spin** (I_mI diagonal). These are model conditions, not experimentally prepared
states; optical pumping into the stretched state is assumed, not shown.

## 5c. Model observables vs physical metrics (issue #10)

| Symbol | Meaning | Physical status |
|---|---|---|
| Pm | final m-manifold population | model observable |
| n_emit_expected_RF | EXPECTED spontaneous emissions during the RF segment only, ∫ΓTr(P_m ρ)dt | model observable (ensemble average, not a photon counter) |
| loss | 1 − Tr(ρ) | numerical trace deviation (~1e-16), NOT a physical loss |
| S = Pm(I>0)/Pm(I=0) | modeled population ratio | model quantity; undefined if Pm(I=0)=0 |
| xp | S·xf/((S−1)xf+1) | conditional in-model number, ideal separation assumed — never a measured purity/yield |

## 6. Honest limitations of W2 (it does not inherit W1's strengths)

- W2 does **not** remove the metastable-state requirement: the RF pulse
  (t_RF = rf_area/(2π·10 MHz) ≈ 67.7 ns at the best scanned area 4.26 — note: 50 ns is the
  π-area pulse; the scan is a discrete 16-point grid, so 4.26 is a grid maximum, not a proven
  continuous optimum)
  must be much shorter than τ_m (τ = 17.2 ns fails with Pm(I=0)=0.98; τ ≳ 1 µs needed).
- With the corrected I_x operator, W2 **is** Doppler-tolerant at broadband Ω (unlike W1):
  no cooling needed in-model; the Pm(I=0) residual 1.7e-5 comes from detuning during the
  optical π and scales as (σ_D/Ω)².
- W2's own new knob is RF power/phase: RF area scan is done; **RF phase scan and
  off-resonance RF are not yet done**.
- Combined-perturbation budget for W2 is **not yet computed**.
- No real molecule realizes the assumed (J_g, J_m, I, A_g, A_m, τ_m).

## 7. Next steps (in order)

1. `test_w2.py` — analytic anchors (this commit).
2. Combined-perturbation W2 run (Doppler + decay-during-RF + Zeeman + polarization),
   including isotope shift — mirroring W1's `cooling_combined.py`.
3. RF phase / off-resonance scan at the Ω/A=10 optimum.
4. Carrier-molecule search with measured A, τ (P2, shared with W1/W3).

## Files

- `rf_assisted.py` — F-only sequence scan (historical) → `results_w2.json`
- `robustness_w2.py` — full-M unitary + decay-during-RF + Doppler → `results_w2_fullM.json`
- `test_w2.py` — analytic/unit test anchors → `results_test_w2.json`
- `README.md` — overview and corrected numbers

## Explicit model assumptions (issue #55, contract #43 aneks v2.1 pkt 6)

- **Closed cycle:** the W2 Lindblad decay contains only the 3 m→g jump operators and no
  loss channel. This is now an EXPLICIT model assumption, exported as
  `closed_cycle: true` + `eta_loss: "unknown"` in results (`model_assumptions` block /
  params), never an implicit consequence of incomplete data. `closed_cycle: true` is
  NOT a verified fact of zero loss — per the #43 contract it forces
  `applicability: "conditional"` until #52 (measured branching ratios) closes.
- **eta_loss semantics:** fractional population lost OUTSIDE the modeled g↔m cycle per
  full optical–RF–optical sequence in the considered process; `"unknown"` while #52 open.
- **B states (#51):** `b_state_ground`/`b_state_excited` ∈ {measured_nonzero,
  measured_zero, unknown}; unmeasured B is `unknown`, never silently `0.0`.
- **τ metadata (#53):** every decay row carries a contract `tau` object
  {value[s], uncertainty, status ∈ measured/scan/model/unknown/stable} + `tau_source`;
  scanned τ (17.2 ns / 1 µs / 10⁶ µs) is `status: "scan"`, never a bare number.
