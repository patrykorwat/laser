# Reproduction and verification of arXiv:2605.00959

**Paper:** J. Levitt, *Separation of even-even from even-odd isotopes using ultrafast lasers*, arXiv:2605.00959 (2026). Source: [paper.pdf](paper.pdf), extracted text: [paper.txt](paper.txt).

**Date:** 2026-12-29. **Code:** `wigner.py` (exact Wigner 6j, matches sympy to 1e-17), `sim.py` (model), `verify.py`, `optimize.py`/`optimize2.py`/`optimize3.py`, `extend_scan.py` (cron worker). **Results:** `results.json`, `results_opt*.json`, `results_ext.json`, log: [progress.log](progress.log).

## Scope, caveats and review notes

1. **Simulation correctness ≠ physical-model validity.** Everything above is verified *within the paper's model* (machine-precision cross-checks vs QuTiP). That the equations are solved correctly does not prove a real molecule realizes the assumed level scheme. The earlier 99.4% single-pass W1 figure was a conditional result **of the F-only reduced model only** (σ_area ≤ 0.01 rad, Pm(I>0) ≈ 0.55, ideal separation step); it is **not supported** by the full M-resolved model (no selectivity for ps pulses; xp ≲ 3% / ≲ 59% for ns pulses with decay, see `../w1/MODEL_VALIDITY_AUDIT.md`) and is not a measurement.
2. **UF₆ is used only for kinetics** (molar mass → v_rel = 190 m/s, collision rates). Neutral UF₆ is closed-shell/diamagnetic (U(VI), 5f⁰6d⁰) and is **not** the working molecule. Carrier candidates with an open shell: UCl₄/UF₅ vapor (U), FeCl₃ vapor (⁵⁷Fe); a QC pipeline demo (PySCF, `../w1/mol_pipeline.py` → `../w1/results_mol.json`) and a separation-step model (`../w1/separation_sim.py` → `../w1/results_separation.json`) exist, but spectroscopic validation on a real carrier is still open (see ../w1/DEVICE_BUILD.md §9).
3. **Patents:** US 63/974,702, 63/996,961 (and 64/074,653) are *provisional* applications — not examined, no published claims, not granted patents. As of 2026-12-29 no non-provisional counterparts claiming their priority are publicly visible (searched Google Patents/WIPO); they would typically appear ~12–14 months after the provisional filing. The only public Cortex Fusion patents concern *fusion* (WO2023158458A2, WO2025207152A2), not enrichment. The W1/W2/W3 section below is a **design-around hypothesis, not a freedom-to-operate opinion**; claim scope of the future non-provisionals is unknown and may be broader than the paper. Note also: the arXiv preprint (2026-05-01) is a public disclosure — prior art against later filings and a potential bar to foreign patents; the company website presenting it as "peer-reviewed science" is misleading (arXiv is a preprint server).
4. **Three separate tracks, not one:** (a) physics mechanism — verified in-model; (b) device — hypothesis until a real carrier molecule and separation cross-sections are measured; (c) IP — unverified portfolio; monitor USPTO Patent Center / Google Patents for the non-provisional publications and get a real FTO opinion before any deployment.

## Model (as in the paper)

Basis |g,F⟩ ⊕ |m,F′⟩ with F = |J−I|…J+I. Dipole couplings from Eq. (1):

c_{FF′} = (−1)^{F′+Jg+I+1} √((2F+1)(2F′+1)) { Jg Jm 1 ; F′ F I }.

Broadband pulse: H_drive = (Ω/2)·C/c_rms, where **c_rms² = (1/n_channels)·Σ c²** — this normalization ("π pulse on the root-mean-square coupling") is what reproduces Table I. H_free = diag(E_g(F), E_m(F′)) with E_J(F) = (A_J/2)K + B_J·K(K+1), K = F(F+1)−J(J+1)−I(I+1). Thermal initial state ρ0 = Σ_F w_F |g,F⟩⟨g,F|, w_F ∝ (2F+1). Ramsey sequence: U1 = exp(−iH_drive π/Ω), U_τ = exp(−iH_free τ), U2 = U1†, and Pm = Tr(P̂_m U2 U_τ U1 ρ0 U1† U_τ† U2†).

## Verification of the theses

| Thesis | Verdict |
|---|---|
| Pm(I=0) = 0 exactly for all Ω, τ | **TRUE** — max \|Pm\| ≈ 1e-31. Proof: for I=0, H_free = 0, hence U2 U_τ U1 = I. Also holds for *any* pulse area θ |
| Table I (10 systems) | **REPRODUCED** — max deviation 0.005 (paper rounding), e.g. (4,5,7/2): 0.4443 vs 0.444; (5,6,9/2): 0.4540 vs 0.454 |
| dim = ng+nm; 21 channels for (4,5,7/2) | **TRUE** (8+8 = 16; 21 ΔF = 0,±1 channels) |
| Pm(τ) rises, overshoots, converges on ~1/A_HF | **TRUE** — max 0.569 at τ ≈ 10.8 ns, converging to 0.4443 (see [Fig. 2a reproduction](figs/fig2a.png)) |
| Pm independent of Ω above Ω/A_HF ~ 10 (two decades) | **TRUE qualitatively** in the full model (H_free also during the pulse): plateau 0.447 for Ω/A_HF ≳ 50, drop below ~10 (see [Fig. 2b reproduction](figs/fig2b.png)). **Caveat: in the paper's own split propagators (U1 = exp(−iH_drive π/Ω)) Pm is exactly Ω-independent for ALL Ω** — Fig. 2b requires H_free during the pulse; an internal inconsistency of the paper |
| Pm(I>0) ∈ [0.23, 0.47], lowest for I = 1/2, grows with I | **TRUE for the Table I rows** (0.27–0.47; the I=1/2 rows are lowest). Over the full grid (396 systems): range [0.06, 0.54]; the mean grows with I (0.33→0.38), the minimum is non-monotonic |
| Single-pass enrichment > 90% from 0.7% feed "at a few torr" | **FALSE as stated, but achievable at other operating points** — see the dedicated section below |
| δΩ/Ω ~ 2BR/∆int < 1e-5 at R = 100, B = 0.01 cm⁻¹, ∆int = 1e4 cm⁻¹ | **ARITHMETIC ERROR**: 2·0.01·100/1e4 = **2e-4**, not < 1e-5 (off by 20×) |
| Pcoll linear in P and τ (Eq. 3) | **TRUE** (note: the linear formula exceeds 1 at high P — it saturates physically) |

## Is >90% single-pass enrichment from 0.7% feed achievable?

**Yes — nothing forbids it; the paper's specific conditions just don't deliver it.**
From Eq. (2), xp ≥ 0.9 with xf = 0.007 requires **S ≥ 1277**, i.e. the I = 0 residual must satisfy Pm(I=0) ≤ Pm(I>0)/1277 ≈ **3.5e-4** (for Pm(I>0) = 0.444). With Eq. (3), Pcoll = n σd v_rel τ, this becomes a simple budget (UF6, 300 K, v_rel = 190 m/s, σd = kinetic ≈ 1.1e-18 m²):

**P·τ ≤ 0.05 torr·ns.**

| Pressure | max τ for xp ≥ 90% | required hyperfine spread 1/τ |
|---|---|---|
| 3 torr ("a few torr") | ≤ 0.017 ns | ≥ ~60 GHz |
| 0.3 torr | ≤ 0.17 ns | ≥ ~6 GHz |
| 0.1 torr | ≤ 0.5 ns | ≥ ~2 GHz |
| 0.03 torr | ≤ 1.7 ns | ≥ ~0.6 GHz |
| 0.01 torr | ≤ 5 ns | ≥ ~0.2 GHz |

Concrete xp values (σd = kinetic): 3 torr & τ = 8 ns → xp = **1.9%**; 1 torr & 8 ns → 5.4%; 0.1 torr & 8 ns → 36%; 0.01 torr & 8 ns → 85%; 3 torr & τ = 20 ps → 88%; with the optimized τ* ≈ 1–3 ns at 0.03 torr → **95%**.

So the claim "a few torr → Pcoll ~ 1e-4 → >90%" is off by 2–3 orders of magnitude: within the paper's own τ range (1–100 ns), a few torr give Pcoll ~ 0.02–2 (xp of only a few percent). >90% single pass is realistic at ~0.01–0.1 torr with ns-scale dark time, or at a few torr only with a ~60 GHz hyperfine spread (τ ~ 15 ps). Additional floors for I = 0 — detuning (σ/Ω)² and beam nonuniformity (δI/I)² — must each also stay below ~3.5e-4. A smaller dephasing cross section σd < kinetic helps linearly.

![Enrichment feasibility frontier](figs/fig_enrichment.png)

## A more optimal process (verified numerically)

1. **Simulation:** closed form of the dephased limit, Pm = Σ_n (Uρ0U†)_nn (U P_m U†)_nn with U = exp(−iθ/2 · Cn) — a single `expm`, O(dim³): 0.06 ms vs 20 ms for a 300-point propagation (×340 faster), exact in the impulsive + dephased limit; Pm(I=0) = 0 analytically, no simulation needed.
2. **Physics — pulse area:** π is NOT optimal. θ* ≈ 0.3–0.74π (system-dependent) gives Pm up to ≈ 0.51 (vs 0.44–0.47 at π); selectivity is preserved exactly for any θ (Pm(I=0) = 0). For (Jg,Jm) = (1,2) with I ≥ 5/2 and θ ≈ 1.11 rad: **Pm ≈ 0.61**.
3. **Choice of system:** small J (Jg = 1, Jm = 2) and large nuclear spin I → Pm ≈ 0.54–0.61 (vs 0.44 for ²³⁵U with Jg=4, Jm=5).
4. **Dark time τ*:** only up to ~95% of the plateau (~2–3/hyperfine spread), not 8 ns. Since Pcoll ∝ τ, the pressure ceiling scales as P_max ∝ 1/τ* ∝ A_HF — choose molecules with a large hyperfine spread. For a 1 GHz spread: τ* ≈ 2.6 ns, xp > 90% for P ≲ 0.02 torr (σd = kinetic); for a 30 GHz spread: τ* ≈ 0.26 ns, P ≲ 0.19 torr (see [τ scan](figs/tau_scan.png)).
5. **Practical conclusion:** >90% in a single pass is realistic only at ~0.02–0.2 torr (for σd ~ kinetic) — "a few torr" from the paper would require σd ~ 10–100× below the kinetic cross section, or a cascade. The optimization (θ*, τ*, choice of J, I, large A_HF) raises Pm from 0.44 to ~0.6 and shortens the required τ by ~30×.

## Model validity audit

[MODEL_VALIDITY_AUDIT.md](MODEL_VALIDITY_AUDIT.md) classifies every headline number into:
computed here / confirmed by experiment or literature / pure model assumption.

## Molecule & separation pipeline (review items 1 and 6, simulated)

- **`../w1/mol_pipeline.py`** (PySCF 2.5.0 in `.venvqc`, Python 3.12): UHF + TDA on a demo open-shell molecule **FeH** (Fe: I=0 isotopes ⁵⁴,⁵⁶,⁵⁸ vs ⁵⁷Fe I=1/2): ground quartet (S²=4.7, spin contamination noted); Fermi-contact hyperfine at ⁵⁷Fe **A ≈ −136 MHz** (formula calibrated on H atom: 1285 vs 1420 MHz, finite-basis accuracy); working TDA transition **3.78 eV (328 nm), f = 0.094, d = 2.55 D**, radiative lifetime **τ ≈ 17 ns** (single channel). Fed into the separator model (Jg=3.5, Jm=4.5, I=1/2, A_HF=0.136 GHz): F-only model **Pm(I>0) = 0.456 at the single 2π pulse, Pm(I=0) = 2.3e-32** (superseded by the full M model for ps pulses; earlier text said Jg=4.5/Jm=5.5 and 0.443 — corrected to match `results_mol.json`) (`../w1/results_mol.json`). For real actinide carriers (UCl₄/UF₅) the same pipeline needs relativistic SOC methods (DIRAC/ORCA) — heavier but standard.
- **`../w1/separation_sim.py`** (review item 6): rate model of the separation step after the 2π pulse — ionization of m with σ_ion = 1e-21 m² at 1e9 W/cm² (k_ion ≈ 40/ns) collects the trapped population; xp = 99.37% (F-only W1 input, **superseded**: the separation step cannot recover selectivity the pulse does not provide) even with only τ_m = 1 µs and a 100 ns delay (`../w1/results_separation.json`). Lifetime requirement: τ_m > 100× the separation delay for <1% loss (10 ns delay ⇒ τ_m > 1 µs — easily met by Laporte-suppressed f–f states; a *bright* 17 ns state like the FeH demo would not survive a 1–10 ns delay, so the pipeline must select dark/metastable transitions).

## Numerical-verification evidence (`crosscheck.py`, `mc_sim.py`)

Yes — this is real numerical simulation, cross-checked at machine precision:

- **QuTiP vs this code** (the paper says it used QuTiP; `crosscheck.py` runs the identical propagation in QuTiP 5.4.0 inside `.venv`): max |ΔPm| = **5.6e-17** over a 4×4 (Ω, τ) grid.
- Internal consistency: unitarity ‖U†U−I‖ = 6.7e-16, Tr ρ = 1.000000000000000, Hermiticity 1.4e-17, `expm` vs eigendecomposition 1.8e-15.
- Closed-form dephased limit 0.444271 vs average over 200 random τ ∈ [20,400] ns of full propagation: 0.4344 ± 0.004 (converges; single long τ oscillates).
- **Monte-Carlo with realistic noise** (`mc_sim.py`, 4000 trajectories per point, batched — auto-uses torch/CUDA when available, so it can run on a 2×GB10 DGX Spark with larger N): intensity noise δI/I = 1%, detuning noise σ = 50 MHz, Poisson collision kicks during τ = 8 ns:
  - Pm(I=7/2) = **0.454 ± 0.001** (std 0.056), almost pressure-independent for P ≤ 10 torr (noise averages the phases toward the dephased limit);
  - Pm(I=0) = **4.9e-4 ± 2e-5**, dominated by the (δI/I)² intensity-noise term, not by collisions at τ = 8 ns (λ_coll ≤ 0.06 at 10 torr);
  - ⇒ S ≈ 930, xp ≈ 87% from 0.7% feed at ≤ 10 torr with 1% beam noise — confirming the >90% claim needs δI/I ≲ 0.5% (or shorter τ / lower P), consistent with the P·τ budget above.

![Monte-Carlo Pm vs pressure with error bars](figs/fig_mc.png)

## Figures

![Fig. 2a reproduction: Pm vs dark time](figs/fig2a.png)

![Fig. 2b reproduction: tau-averaged Pm vs Rabi frequency](figs/fig2b.png)

![Pm(tau) scan for choosing tau*](figs/tau_scan.png)

![Optimal pulse area theta* vs pi](figs/fig_area.png)

![Pm grid over (Jg, I) at Jm = Jg+1](figs/fig_grid.png)

![Choosing tau*: Pm plateau vs collisional floor](figs/fig_tau_star.png)

## Patent work-around (US 63/974,702, 63/996,961, 64/074,653 — Cortex Fusion Systems)

The paper discloses that the method is patented. The provisionals are unpublished, but the disclosed invention is specific: a **broadband Ramsey sequence π–τ–π† with a dark interval τ, selectivity from the failure of the spin echo under hyperfine dephasing, trapping in the excited manifold**. The candidates below each drop at least one essential element; all are verified with the same simulation framework (`../w1/workaround.py`, `../w2/results_w2.json`):

| Candidate | Sequence | Drops | Pm(I=0) | Pm(I>0) best |
|---|---|---|---|---|
| Patented (baseline) | optical π – dark τ – optical π† | — | 0 (exact) | 0.444 (4,5,7/2) |
| **W1: single broadband 2π pulse** | one pulse, area 2π, **no second pulse, no dark interval** | Ramsey sequence, dark interval, time-reversed pulse | **0 exactly** (U = e^{−iπσx} = −I; verified 9e-32) | F-only model: 0.5545 (4,5,7/2); 0.649 (1,2,1/2) — **full M model: ≈0 (ps), ≤0.25 (ns, with decay Pm(I=0) 0.07–0.37)**; F-only values are earlier 0.460/0.575 used the echo formula and are superseded |
| **W2: RF-assisted** | optical π – RF π on m-manifold hyperfine (exists only for I>0) – optical π, **same phase** | time-reversed pulse, dark interval; selectivity element = RF transition | **0 exactly** | **0.65** (1,2,1/2) |
| W3: dark-state pumping | single π pulse in a Jg>Jm system (ng>nm ⇒ dark states for I>0) | Ramsey sequence, dark interval | Pm=1 (I=0 fully excited) | Pm(I>0)≈0.45–0.50, S≈2/pass |

**Why W1 looked attractive (superseded — see the W1 status update below):** with no dark interval, the collisional floor is set by the pulse duration t_p = 2π/Ω (ps), not by τ (ns) — Pcoll shrinks ~400× at the same pressure. Numerically (UF6, 300 K, kinetic σd): at 3 torr with Ω/2π = 1 THz (1 ps pulse), xp = 99.4% in a single pass; at 10 torr and 200 GHz, xp = 90.4% — **F-only model values, superseded by the full model (ps: no selectivity)**. This also fixes the patented scheme's enrichment problem (above) at ordinary pressures.

![W1: single 2pi pulse](../w1/figs/fig_workaround_2pi.png)

![Work-around comparison](../w2/figs/fig_workaround_compare.png)

![W1 enrichment vs pressure](../w1/figs/fig_workaround_enrichment.png)

**Fallback (W4):** narrowband hyperfine-resolved excitation (cw laser with linewidth ≪ A_HF, tuned to the single I=0 line) — classical prior art (e.g. US5443702A era), not touching the broadband/Ramsey claims, at the cost of giving up ultrafast lasers.

### Detailed study of the alternatives (`../w3/cpt_steady.py`, `../w2/rf_assisted.py`, `../w1/results_single.json, ../w2/results_w2.json, ../w3/results_w3.json`)

> [!WARNING]
> **W1 status update:** the W1 numbers below come from the F-only reduced model. The full M-resolved model ([../w1/MODEL_VALIDITY_AUDIT.md](../w1/MODEL_VALIDITY_AUDIT.md)) shows **no selectivity for ps pulses**, and in the ns hyperfine-resolved regime decay limits xp to ≲3% (τ_rad = 17 ns) / ≲59% (τ = 1 µs). The 99.4% figure is not supported.

- **W1 (single 2π pulse), full model with H_free during the pulse:** Pm(I=0) = 2e-32 at *every* Ω (analytic: U = −I); F-only model: Pm(I>0) = 0.55 (4,5,7/2), 0.59 (2,3,5/2), flat for Ω/2π ≳ 5–10 GHz (**full M model: Pm(I>0) → 0 for Ω ≫ A_HF**). **Correction:** the first W1 table in `../w1/workaround.py` mistakenly used the dephased *echo* formula; the true single-pulse impulsive values (`../w1/single_pulse.py`, `../w1/results_single.json`) are Pm(I>0) = **0.43–0.65** at 2π (0.649 for (1,2,1/2), 0.5545 for (4,5,7/2)). Area tolerance: Pm(I=0) = sin²(δ/2) exactly — σ_area = 0.01 rad → 2.5e-5 → S ≈ 2.2e4 → xp = 99.36% (MC, 20000 shots; F-only model, superseded); σ = 0.05 rad → 6.2e-4 → xp = 86.4%. Collisions during a 1 ps pulse: ~2e-5 at 3 torr (negligible).
- **W2 (RF-assisted π–RF–π, same phase):** optimizing RF area / band / small τ gives Pm(I>0) up to **0.65** (1,2,1/2), 0.59 (2,3,5/2), 0.55 (4,5,7/2); Pm(I=0) = 0 exactly for all RF parameters (U_RF = 0 for I=0, and two same-phase π pulses give U1² = −I).
- **W3 (cw broadband optical pumping + spontaneous decay, CPT):** Lindblad steady state — for systems with ng > nm (Jg > Jm, e.g. (5,4,9/2), (3,2,5/2)) dark states exist and the I>0 population is pumped entirely into them: Pm(I>0) → ~1e-10 while Pm(I=0) = 0.5 (saturated two-level), i.e. **S_ss ~ 10⁹–10¹¹** — essentially perfect selectivity in steady state with *no pulses at all* (cw broadband drive). For ng = nm (no dark states) S_ss = 1 — CPT needs ng > nm. Practical note: needs a decay channel fast enough to pump (Γ ≳ kHz–MHz), i.e. a non-metastable transition, and the separation step must act within the m-state lifetime.

![W1 vs Rabi frequency](../w1/figs/fig_alt_w1_omega.png)

![W3 CPT steady-state selectivity](../w3/figs/fig_alt_w3_cpt.png)

*Caveat:* claim language of the provisionals is not public (non-provisionals typically publish ~18 months after filing); the table above is a design-around against the *disclosed* invention. A formal freedom-to-operate review is recommended once the published claims are available. W1/W2/W3 differ in essential elements (no Ramsey sequence / no dark interval / no time-reversed second pulse / RF selectivity element), which is the standard basis for arguing non-infringement or a narrow reading of the claims.

