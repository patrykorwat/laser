# Reproduction and verification of arXiv:2605.00959

**Paper:** J. Levitt, *Separation of even-even from even-odd isotopes using ultrafast lasers*, arXiv:2605.00959 (2026). Source: [paper.pdf](paper.pdf), extracted text: [paper.txt](paper.txt).

**Date:** 2026-12-29. **Code:** `wigner.py` (exact Wigner 6j, matches sympy to 1e-17), `sim.py` (model), `verify.py`, `optimize.py`/`optimize2.py`/`optimize3.py`, `extend_scan.py` (cron worker). **Results:** `results.json`, `results_opt*.json`, `results_ext.json`, log: [progress.log](progress.log).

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
| Single-pass enrichment > 90% from 0.7% feed "at a few torr" | **FALSE as stated**: Eq. (2) gives xp > 0.9 ⇔ S > 1277 ⇔ Pcoll < 3.5e-4. From Eq. (3) (σd = kinetic ≈ 1.1e-18 m², UF6, 300 K, v_rel = 190 m/s): at 3 torr with τ = 8 ns, Pcoll ≈ 0.17 → S ≈ 2.7, xp ≈ 1.9%. >90% requires P ≲ 0.006 torr (τ = 8 ns), or ≲ 0.02–0.2 torr with τ* ~ 1/hyperfine-spread. "A few torr → Pcoll ~ 1e-4" is overestimated by ~2–3 orders of magnitude (unless σd ≪ kinetic) |
| δΩ/Ω ~ 2BR/∆int < 1e-5 at R = 100, B = 0.01 cm⁻¹, ∆int = 1e4 cm⁻¹ | **ARITHMETIC ERROR**: 2·0.01·100/1e4 = **2e-4**, not < 1e-5 (off by 20×) |
| Pcoll linear in P and τ (Eq. 3) | **TRUE** (note: the linear formula exceeds 1 at high P — it saturates physically) |

## A more optimal process (verified numerically)

1. **Simulation:** closed form of the dephased limit, Pm = Σ_n (Uρ0U†)_nn (U P_m U†)_nn with U = exp(−iθ/2 · Cn) — a single `expm`, O(dim³): 0.06 ms vs 20 ms for a 300-point propagation (×340 faster), exact in the impulsive + dephased limit; Pm(I=0) = 0 analytically, no simulation needed.
2. **Physics — pulse area:** π is NOT optimal. θ* ≈ 0.3–0.74π (system-dependent) gives Pm up to ≈ 0.51 (vs 0.44–0.47 at π); selectivity is preserved exactly for any θ (Pm(I=0) = 0). For (Jg,Jm) = (1,2) with I ≥ 5/2 and θ ≈ 1.11 rad: **Pm ≈ 0.61**.
3. **Choice of system:** small J (Jg = 1, Jm = 2) and large nuclear spin I → Pm ≈ 0.54–0.61 (vs 0.44 for ²³⁵U with Jg=4, Jm=5).
4. **Dark time τ*:** only up to ~95% of the plateau (~2–3/hyperfine spread), not 8 ns. Since Pcoll ∝ τ, the pressure ceiling scales as P_max ∝ 1/τ* ∝ A_HF — choose molecules with a large hyperfine spread. For a 1 GHz spread: τ* ≈ 2.6 ns, xp > 90% for P ≲ 0.02 torr (σd = kinetic); for a 30 GHz spread: τ* ≈ 0.26 ns, P ≲ 0.19 torr (see [τ scan](figs/tau_scan.png)).
5. **Practical conclusion:** >90% in a single pass is realistic only at ~0.02–0.2 torr (for σd ~ kinetic) — "a few torr" from the paper would require σd ~ 10–100× below the kinetic cross section, or a cascade. The optimization (θ*, τ*, choice of J, I, large A_HF) raises Pm from 0.44 to ~0.6 and shortens the required τ by ~30×.

## Figures

![Fig. 2a reproduction: Pm vs dark time](figs/fig2a.png)

![Fig. 2b reproduction: tau-averaged Pm vs Rabi frequency](figs/fig2b.png)

![Pm(tau) scan for choosing tau*](figs/tau_scan.png)

## Cron loops (active during the session)

- every 30 min: `extend_scan.py` — extends the grid (Jg ≤ 10, I ≤ 8.5) and logs to `progress.log` / `results_ext.json` (latest run: 396 systems, convergence test on a 4001-point area grid, max |ΔPm_max| = 4.9e-05)
- hourly: `cron_verify.sh` — re-runs `verify.py` and logs the md5 of `results.json` (reproducibility check; md5 stable across runs)
