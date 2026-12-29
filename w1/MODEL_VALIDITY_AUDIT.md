# W1 model validity audit — what is computed, confirmed, assumed

**License:** CC BY 4.0 ([../LICENSES.md](../LICENSES.md)). Companion to [../sim2605/MODEL_VALIDITY_AUDIT.md](../sim2605/MODEL_VALIDITY_AUDIT.md) (paper-level claims).
No W1 number may migrate into another document as a "confirmed physical fact" unless it is in column 2 **and** survives section "Full M-resolved model" below.

| Claim / number | Computed (this repo) | Confirmed by experiment/literature | Pure model assumption |
|---|---|---|---|
| Pm(I>0) = 0.43–0.65 (single 2π pulse, W1) | `w1/results_single.json` | — | impulsive limit; (Jg,Jm,I) values; no collisions during ps pulse (λ~2e-5 @3 torr, computed) |
| xp = 99.36% single pass | `w1/results_single.json` (MC, σ_area=0.01 rad) | — | σ_area ≤ 0.01 rad; ideal separation step; U-model (4,5,7/2) with xf=0.007 |
| xp = 99.37% with separation step | `w1/results_separation.json` | — | σ_ion = 1e-21 m² (assumed!), τ_m ≥ 1 µs (assumed), k_ion; purity ≠ yield (yield drops to 0.07 at 100 ns delay) |
| FeH: A_HF(⁵⁷Fe) ≈ −136 MHz | `w1/mol_pipeline.py` (UHF/def2-SVP) | H-atom check 1285 vs 1420 MHz (10% off, no core corr.); S² = 4.72 vs 3.75 (spin contamination) | basis set, no SOC, no core polarization, A_m = A_g assumed |
| FeH: transition 3.78 eV, f=0.094, d=2.55 D, τ_rad ≈ 17 ns | TDA (12 states) | literature: FeH ground X⁴Δ₇/₂ (Λ=2, S=3/2) — used for Jg=3.5, Jm=4.5 | Jm assumed = Jg+1; single decay channel for τ |
| FeH Pm(I>0) = 0.4559 at 2π | impulsive model (A_HF-independent by construction); full model shows A_HF entering at finite Ω | — | mapping molecular Λ,S,Ω → effective (Jg,Jm) |
| W1 robustness beyond scalar two-level (F-only model) | `w1/results_msub.json`: linear pol. → xp ≈ 1.8%; Gaussian beam needs ≤0.1 w0 aperture | — | M-uniform Rabi frequency (stretched state + circular pol.), flat-top beam, single rotational level — **not shown** |

## Full M-resolved model (`full_M_model.py` → `results_fullM.json`) — **supersedes the F-only Pm(I>0) numbers**

Uncoupled basis |J M_J⟩|I M_I⟩, H = (Ω/2)·D_q + A_J (J·I), CG dipole matrix elements, nuclear spin unpolarised.
Single 2π pulse (area normalised on the stretched coupling for σ⁺, on the rms coupling for linear polarization).

| Case | Ω/A_g | Pm(I=0) | Pm(I>0) |
|---|---|---|---|
| (1,2,1/2) σ⁺ from stretched M | impulsive (≥1000) | 0 | **0** (→1e-5) |
| (1,2,1/2) σ⁺ stretched | 3 / 10 / 30 | 0 | 0.124 / 0.021 / 0.002 |
| (4,5,7/2) σ⁺ stretched | 1 / 10 / 100 | 0 | 0.22 / 0.25 / 0.002 |
| (1,2,1/2) linear | impulsive | 0.046 | 0.046 (no selectivity) |
| (4,5,7/2) linear | impulsive | 0.236 | 0.236 (no selectivity) |

**Findings**
1. Electric dipole acts only on the electronic part. In the impulsive limit (pulse ≪ 1/A_HF) the nuclear spin is a
   spectator, so I>0 and I=0 evolve identically: **W1 has zero selectivity** (stretched: both 0; linear: both equal).
   The F-only value Pm(I>0)=0.4–0.65 comes from treating each F-channel as one scalar coupling with c_rms
   normalisation and no M structure — it is a property of that reduced model, not of the full physical system.
   The same reduction is harmless for the echo only because the dark interval's H_free is what creates selectivity there.
2. Selectivity appears only when Ω ≲ 10–30·A_HF (hyperfine acting during the pulse). With A_HF ~ 30 MHz that means
   pulses of ≳ 10 ns, i.e. hyperfine-resolved excitation (conceptually close to the narrowband fallback W4), with
   Pm(I>0) ≲ 0.25 and exact Pm(I=0)=0 only for a perfect stretched two-level and perfect area.
3. Consequently the 99.36% / 99.37% / FeH 99.7% single-pass numbers above are **not supported** by the full model
   for ps pulses; they hold only inside the F-only reduced model. Status of W1 as a "ps broadband" design-around: **refuted at this level of modelling** (not a statement about patent scope).

**Open:** include spontaneous decay/collisions in the slow-pulse regime, quadrupole B, and optical pumping into the stretched state.

Reproduce: `python3 w1/full_M_model.py` (from repo root, ~1 s).
