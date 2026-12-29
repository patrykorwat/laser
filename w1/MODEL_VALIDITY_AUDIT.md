# W1 model validity audit — what is computed, confirmed, assumed

**License:** CC BY 4.0 ([../LICENSES.md](../LICENSES.md)). Companion to [../sim2605/MODEL_VALIDITY_AUDIT.md](../sim2605/MODEL_VALIDITY_AUDIT.md) (paper-level claims).
No W1 number may migrate into another document as a "confirmed physical fact" unless it is in column 2 **and** survives section "Full M-resolved model" below.

| Claim / number | Computed (this repo) | Confirmed by experiment/literature | Pure model assumption |
|---|---|---|---|
| Pm(I>0) = 0.43–0.65 (single 2π pulse, W1) | `w1/results_single.json` | — | impulsive limit; (Jg,Jm,I) values; no collisions during ps pulse (λ~2e-5 @3 torr, computed) |
| xp = 99.36% single pass | `w1/results_single.json` (MC, σ_area=0.01 rad) | — | σ_area ≤ 0.01 rad; ideal separation step; U-model (4,5,7/2) with xf=0.007 |
| xp = 99.37% with separation step — **HISTORICAL, F-only scalar model** (`separation_sim.py` uses `sim2605.sim.System`) | `w1/results_separation.json` | — | σ_ion = 1e-21 m² (assumed!), τ_m ≥ 1 µs (assumed), k_ion; purity ≠ yield; Pm(I>0)=0.5545 is the F-only value, NOT the full-M one |
| xp with separation step on the FULL-M model | `w1/results_separation_fullM.json` (`separation_fullM.py`) | — | baseline Pm + MC area jitter σ=0.01 rad, τ=1 µs: best xp = **58.45%** (decay floor Pm(I=0)=1.27e-3 dominates); decay-free unitary variant with jitter: xp = **98.60%** (S=1.0e4) — conditional, no decay |
| FeH: A_HF(⁵⁷Fe) ≈ −136 MHz | `w1/mol_pipeline.py` (UHF/def2-SVP) | H-atom check 1285 vs 1420 MHz (10% off, no core corr.); S² = 4.72 vs 3.75 (spin contamination) | basis set, no SOC, no core polarization, A_m = A_g assumed |
| FeH: transition 3.78 eV, f=0.094, d=2.55 D, τ_rad ≈ 17 ns | TDA (12 states) | literature: FeH ground X⁴Δ₇/₂ (Λ=2, S=3/2) — used for Jg=3.5, Jm=4.5 | Jm assumed = Jg+1; single decay channel for τ |
| FeH Pm(I>0) = 0.4559 at 2π | impulsive model (A_HF-independent by construction); full model shows A_HF entering at finite Ω | — | mapping molecular Λ,S,Ω → effective (Jg,Jm) |
| W1 robustness beyond scalar two-level (F-only model) | `w1/results_msub.json`: linear pol. → xp ≈ 1.8%; Gaussian beam needs ≤0.1 w0 aperture | — | M-uniform Rabi frequency (stretched state + circular pol.), flat-top beam, single rotational level — **not shown** |

## Full M-resolved model (`full_M_model.py` → `results_fullM.json`) — **supersedes the F-only Pm(I>0) numbers**

Uncoupled basis |J M_J⟩|I M_I⟩, H = (Ω/2)·D_q + A_J (J·I), CG dipole matrix elements, nuclear spin unpolarised.
Single 2π pulse (area normalised on the stretched coupling for σ⁺, on the rms coupling for π polarization (q=0)).

| Case | Ω/A_g | Pm(I=0) | Pm(I>0) |
|---|---|---|---|
| (1,2,1/2) σ⁺ from stretched M | impulsive (≥1000) | 0 | **0** (→1e-5) |
| (1,2,1/2) σ⁺ stretched | 3 / 10 / 30 | 0 | 0.124 / 0.021 / 0.002 |
| (4,5,7/2) σ⁺ stretched | 1 / 10 / 100 | 0 | 0.22 / 0.25 / 0.002 |
| (1,2,1/2) π-polarization q=0 | impulsive | 0.046 | 0.046 (no selectivity) |
| (4,5,7/2) π-polarization q=0 | impulsive | 0.236 | 0.236 (no selectivity) |

**Findings**
1. Electric dipole acts only on the electronic part. In the impulsive limit (pulse ≪ 1/A_HF) the nuclear spin is a
   spectator, so I>0 and I=0 evolve identically: **W1 has zero selectivity** (stretched: both 0; linear: both equal).
   The F-only value Pm(I>0)=0.4–0.65 comes from treating each F-channel as one scalar coupling with c_rms
   normalisation and no M structure — it is a property of that reduced model, not of the full physical system.
   The same reduction is harmless for the echo only because the dark interval's H_free is what creates selectivity there.
2. Selectivity appears only when Ω ≲ 10–30·A_HF (hyperfine acting during the pulse). With area 2π and
   Ω = 2π·r·A_g the pulse length is t_p = 1/(r·A_g); for A_g = 30 MHz: Ω/A_g = 1 → 33 ns, 3 → 11 ns,
   10 → 3.3 ns, 30 → 1.1 ns. So the hyperfine-resolved regime spans ~1–33 ns (≳10 ns only for Ω/A_g ≲ 3),
   i.e. it is a ns narrowband-ish excitation (conceptually close to the narrowband fallback W4), with
   Pm(I>0) ≲ 0.25 and exact Pm(I=0)=0 only for a perfect stretched two-level and perfect area.
   The original ps broadband variant (pulse ≪ 1/A_HF) has zero selectivity in the full model — see point 1.
3. Consequently the 99.36% / 99.37% / FeH 99.7% single-pass numbers above are **not supported** by the full model
   for ps pulses; they hold only inside the F-only reduced model. Status of W1 as a "ps broadband" design-around: **refuted at this level of modelling** (not a statement about patent scope).

**Open:** include spontaneous decay/collisions in the slow-pulse regime, quadrupole B, and optical pumping into the stretched state.

Reproduce: `python3 w1/full_M_model.py` (from repo root, ~1 s).

## Slow-pulse regime with spontaneous decay (`slow_pulse_decay.py` → `results_slow.json`)

Full M model + Lindblad decay m→g (CG branching) during the pulse; stretched σ⁺, area 2π, A_g = 30 MHz, A_m = 25 MHz,
xf = 0.007. Pm at the end of the pulse.

| System | τ_rad | Ω/A_g | t_p (ns) | Pm(I=0) | Pm(I>0) | S | xp |
|---|---|---|---|---|---|---|---|
| (4,5,7/2) | ∞ (exact unitary) | 10 | 3.3 | 0 (analytic, 2e-32) | 0.252 | undefined (ratio 0-denominator) | **no finite value** — earlier "100%/99.9966%" was an artefact, see below |
| (4,5,7/2) | 17.2 ns (FeH-like) | 10 | 3.3 | 0.068 | 0.286 | 4.2 | **2.9%** |
| (4,5,7/2) | 17.2 ns | 1–100 | 0.3–33 | 0.007–0.37 | 0.01–0.29 | 0.5–4.2 | ≤ 2.9% |
| (4,5,7/2) | 1 µs | 10 (best) | 3.3 | 1.3e-3 | 0.253 | 202 | **58.8%** |
| (1,2,1/2) | 17.2 ns | 3 (best) | 11 | 0.19 | 0.27 | 1.4 | 1.0% |
| (1,2,1/2) | 1 µs | 3 (best) | 11 | 4e-3 | 0.13 | 31 | 17.8% |

**Findings**
1. Without decay Pm(I=0) = 0 analytically, so S and xp are **undefined**, not "~1e6 / 99.9966%". The earlier value Pm(I=0) = 5e-8 was ODE-integration error
   (`solve_ivp`, rtol 1e-8) in the denominator of S; fixed by exact `expm` for τ=∞ and DOP853 rtol 1e-11 (floor now 7e-13, tested). Decay rows are unchanged to 3 digits.
2. Decay during the pulse breaks the I=0 closed two-level: Pm(I=0) ≈ Γ·t_p-limited (0.07–0.37 at τ = 17 ns). For an allowed
   transition (FeH-like, 17 ns) selectivity is S ≈ 1–4, xp ≤ 3%.
3. Even with τ_rad = 1 µs (metastable-like, which in turn needs a weak, hence high-power, transition) the best case is xp ≈ 59% for the
   (4,5,7/2) model, far from the 99.36% of the F-only reduced model. Optimum is at Ω/A_g ≈ 10 (trade-off between hyperfine acting and decay).
4. Not included: collisions (add ≈ n σ v t_p, ~1e-3–1e-2 at 3 torr for ns pulses — comparable to Pm(I=0) above), quadrupole B,
   realistic stretched-state purity, beam profile. All of these can only lower xp.

**Net status of W1 (current best model):** ps broadband single 2π pulse — no selectivity; ns hyperfine-resolved 2π pulse — selectivity limited by
decay (xp ≲ 3% for allowed transitions, ≲ 59% at τ = 1 µs). The earlier 99.36% claim is an artefact of the F-only reduced model.

## Numerical validation and provenance (added after external review)

- `test_w1.py` (run `python3 w1/test_w1.py`): Lindblad(τ=10¹⁵) = unitary to 1e-8; I=0 floor ≤ 1e-9; tolerance convergence; Tr ρ = 1, ρ = ρ†, ρ ≥ 0
  (checks stored per row in `results_slow.json`); analytic sin²(δ/2) for I=0; impulsive limit I>0 → I=0. All pass.
- Case names: `pi_q0` = π polarization (q=0) with uniform M_J population — *not* generic π polarization (q=0). `stretched` = σ⁺ from M_J=+J_g only
  (assumes ideal optical pumping; a different experimental condition, not a cosmetic variant).
- Lifetimes 17.2 ns and 1 µs are **input parameters**. 17.2 ns is the FeH TDA value and must not be transferred to the (4,5,7/2) U-like case;
  1 µs is an assumption.
- Dipole matrix is normalised to the max Clebsch–Gordan; Ω is an abstract Rabi frequency, not tied to a real transition dipole.
- Items formerly listed as not modelled (collisions, Doppler, isotope shift, Zeeman, polarization, pulse shape, extra decay channel) are now in the robustness budget below. Still not modelled: a real molecule's spectrum, rotational structure/branches, beam profile in the full model (see `m_sublevel.py` for the F-only beam estimate), spatial/optical-thickness effects.

**Reformulated W1 claim:** an idealised selectivity mechanism exists (stretched, decay-free, ns hyperfine-resolved 2π pulse); its robustness to spontaneous emission
is poor (xp ≲ 3% at 17 ns, ≲ 59% at 1 µs) and its realisability for a real species is open. The negative decay result is itself a publishable limit for the defensive publication.

## Quadrupole hyperfine B (`quadrupole.py` → `results_quad.json`)

H_Q = B·[3(J·I)² + 3/2 (J·I) − I(I+1)J(J+1)] / [2I(2I−1)J(2J−1)] added to g and m (B_m = 1.5·B_g), stretched σ⁺, 2π, unitary.
(4,5,7/2), Pm(I>0) at Ω/A_g = 1 / 3 / 10 / 30 / 100:

| B/A_g | 1 | 3 | 10 | 30 | 100 |
|---|---|---|---|---|---|
| 0 | 0.2235 | 0.173 | 0.2521 | 0.0281 | 0.0021 |
| 0.013 (sim.py scale) | 0.2238 | 0.1731 | 0.2520 | 0.0281 | 0.0021 |
| 0.3 | 0.231 | 0.1759 | 0.2489 | 0.0280 | 0.0021 |
| 1.0 (B = A, extreme) | 0.2392 | 0.1837 | 0.241 | 0.0280 | 0.0021 |

B does not act on I=0 (H_Q ≡ 0), so Pm(I=0) is unchanged, but xp still shifts slightly through the
numerator (decay-inclusive scan in `results_robust.json` → `quadrupole_with_decay`:
xp = 58.79 / 58.49 / 57.71% at B/A_g = 0.013 / 0.3 / 1.0). Effect on Pm(I>0) ≤ 7% even at B = A, ≤ 0.2% at the sim.py scale:
**B is not a driver of the W1 conclusions** (the earlier "may be non-negligible for I=7/2" concern is checked and closed for this model; real B values remain unknown for a real molecule).

## Robustness budget (`robustness.py` → `results_robust.json`)

Full M-resolved Lindblad model, stretched σ⁺, (4,5,7/2) vs (4,5,0), 2π, Ω/A_g = 10 (Ω/2π = 300 MHz), τ = 1 µs; **one effect at a time**.
Baseline: Pm(I=0) = 1.25e-3, Pm(I>0) = 0.253, S = 202, **xp = 58.8%**.

| Effect (model input) | Pm(I=0) | Pm(I>0) | xp | Verdict |
|---|---|---|---|---|
| Collisions 0.1 / 1 / 3 / 10 torr (dephasing, σ=π(6 Å)², v=190 m/s, √(2γ)P_m convention) | 1.8e-3 / 7.0e-3 / 1.8e-2 / 5.6e-2 | 0.253 / 0.256 / 0.263 / 0.287 | 49.5 / 20.6 / 9.3 / 3.5% | strong: needs ≲ 0.1 torr |
| Doppler U-like (500 nm, 377 amu, σ_D = 0.16 GHz), Ω/A=10 | 0.116 | 0.191 | **1.2%** | kills selectivity |
| Doppler U-like, Ω/A=100 (3 GHz) | 1.9e-4 | 0.0022 | 7.8% | selectivity regained only with ~no hyperfine signal |
| Doppler FeH-like (328 nm, 57 amu, σ_D = 0.64 GHz), Ω/A=10 / 100 | 0.081 / 0.011 | 0.156 / 0.012 | 1.3 / 0.8% | kills selectivity |
| Isotope shift Δ (laser centred on I=0; I>0 detuned) 0.03 / 0.1 / 0.3 / 1 GHz | 1.25e-3 (unchanged) | 0.264 / 0.191 / 0.243 / 0.053 | — | only I>0 yield changes; laser on the I>0 line instead gives Pm(I=0) up to 0.46 |
| Zeeman 0.5 / 5 / 50 G (g_g=1.0, g_m=1.2 assumed) | 1.25e-3 / 1.25e-3 / 8.4e-2 | 0.252 / 0.247 / 0.114 | 58.8 / 58.1 / 0.9% | needs B ≲ 5 G (shielding) |
| Polarization impurity (π+σ⁻ TOTAL intensity fraction, √(fr/2) amplitude each) 1e-4 / 1e-3 / 1e-2 / 0.1 | 1.3e-3 / 1.5e-3 / 3.6e-3 / 2.6e-2 | 0.253 (all) | 58.4 / 54.6 / 33.0 / 6.5% | needs ≲ 1e-3 purity |
| Gaussian pulse, same area | 1.35e-3 | 0.296 | 60.8% | harmless (shape-insensitive for I=0 resonance) |
| Extra dark decay channel η = 0.01 / 0.1 / 0.5 | 1.2e-3 / 1.1e-3 / 6.2e-4 | 0.253 | 59 / 61 / 74% | **metric artefact**: molecules decaying to a dark state stop being driven and are *lost* (see `loss_*` in the JSON), not separated; do not read as an improvement |

**Findings**
1. The dominant killers are **Doppler broadening** (σ_D ≈ 0.16–0.64 GHz is comparable to or larger than the hyperfine-resolved Rabi frequency Ω/2π ≈ 0.3 GHz needed for any I>0/I=0 contrast) and **collisions**.
   Doppler is addressed by an ASSUMED narrower σ_D (molecular-beam-like; cooling itself is not simulated):
   `cooling_combined.py` → `results_cooling.json` — σ_D ≤ 16 MHz (~2.9 K equivalent) restores xp = 57.5% at Ω/A=10, and σ_D ≤ 5 MHz gives 58.8% = baseline (300 K gives xp = 1.15%). Zeeman by shielding, polarization by ≥10³ purity.
2. At the large Ω/A where Doppler is tolerable the hyperfine contrast itself vanishes in absolute yield
   (Ω/A=100, 300 K: S = 11.9 but Pm(I>0) = 0.0022): **there is no operating point in this model with both high contrast and Doppler tolerance.**
3. `results_cooling.json` → `combined` runs SELECTED perturbations together (Doppler + collisions +
   Zeeman + polarization + quadrupole + dark branch + Gaussian pulse; isotope shift NOT included):
   300 K → xp 4.7% (9 GH nodes; converged value at 31 nodes: 5.5%), cooled 10 MHz → xp 46.6%, no Doppler → 46.7%.
   The collision rate is computed once at 0.1 torr/300 K background gas and reused for the cooled cases
   (beam-through-background scenario). This is worse than any single row but is NOT a formal upper bound for
   all combinations. GH quadrature: default 9 nodes; final-xp convergence vs node count
   (`quadrature_convergence.py` → `results_quad_conv.json`): the cooled case is converged exactly
   (xp = 46.572% for 5–31 nodes); the 300 K combined case converges as 6.08 / 4.79 / 4.70 / 5.26 / 5.44 / 5.47%
   for 5/7/9/15/21/31 nodes, i.e. the 9-node value underestimates the converged one by ~0.8 pp.

## Abstract vs molecular model
All results above use the abstract (J_g, J_m, I) = (4,5,7/2) model with assumed A_g, A_m, τ. The only molecule-derived numbers are FeH (`mol_pipeline.py`: A_HF, 3.78 eV, f, τ = 17 ns for (3.5,4.5,1/2)); they are **not** transferable to the U-like case. No real carrier molecule is identified;
real spectra, rotational structure, g-factors, isotope shifts and branching are open and require measurement (item P2). This cannot be closed by simulation in this repository.
