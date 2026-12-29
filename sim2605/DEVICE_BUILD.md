# Build outline: broadband-laser isotope separator (even-even vs even-odd), non-patented W1 design

**License:** This document and all files added alongside it in `sim2605/` are licensed under **Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0)** — see [LICENSE-CC-BY-SA-4.0.txt](LICENSE-CC-BY-SA-4.0.txt). © 2026 the authors of this repository. You may share and adapt, provided attribution and ShareAlike.

**IP notice:** The Ramsey π–τ–π† hyperfine-echo method of arXiv:2605.00959 is covered by U.S. applications 63/974,702, 63/996,961 (and related filings) assigned to Cortex Fusion Systems, Inc. **This document deliberately describes only the design-around mechanisms W1/W2/W3** (single 2π pulse; RF-assisted; cw CPT pumping) verified in [REPORT.md](REPORT.md), which drop the essential elements of the disclosed invention (no Ramsey sequence, no dark interval, no time-reversed second pulse). A formal freedom-to-operate review is still recommended before any commercial use.

**Regulatory notice:** Enrichment of fissile isotopes (e.g. uranium) is strictly regulated (IAEA safeguards, national NRC/export-control regimes). This outline is for licensed, safeguarded facilities only.

All numbers below are from the verified simulation in this repo (`sim.py`, `verify.py`, `workaround.py`, `alt_study*.py`, `mc_sim.py`; results in `results*.json`).

---

## 1. Physical principle (W1 — primary design)

A volatile paramagnetic molecule has two electronic states |g,Jg⟩ and |m,Jm⟩ (ΔJ = 0,±1) separated by a spin-orbit gap of 0.1–1 eV, with long-lived m (Laporte-suppressed f–f or d–d intra-configuration transition, 10⁻³–10³ s). Nuclear spin I splits each state into hyperfine levels F with dipole couplings c_{FF′} from Wigner 6j (Eq. 1 of the paper).

**One broadband pulse of area exactly 2π** (calibrated on the rms coupling c_rms = √(Σc²/n_channels)):

- **I = 0 (even-even):** single channel with c = 1 → U = e^{−iπσx} = −I → all population returns to |g⟩. **Pm(I=0) = 0 exactly** at any laser intensity (verified to 2e-32 in simulation, all Ω).
- **I > 0 (even-odd):** the 6j coefficients spread the effective pulse area across the (F,F′) channels, so 2π does not close → population is trapped in the excited manifold m: **Pm(I>0) = 0.46–0.59** depending on (Jg,Jm,I); best with small J and large I (Jg=1, Jm=2, I=17/2 → 0.58 at 2π; ²³⁵U-like 4,5,7/2 → 0.55 in the full model with H_free during the pulse).

Key advantage over the patented scheme: **there is no dark interval**, so the collisional floor is set by the pulse duration t_p = 2π/Ω (ps), not by τ (ns).

## 2. Target selection

| Element pair | I (odd isotope) | Suggested transition | Pm at 2π (sim) |
|---|---|---|---|
| ²³⁵U / ²³⁴,²³⁶,²³⁸U | 7/2 | (Jg,Jm) = (4,5) or any large-J f–f line | 0.55 (full model) |
| ⁸⁷Sr / ⁸⁴,⁸⁶,⁸⁸Sr | 9/2 | (5,6) or (6,7) | 0.47–0.55 |
| ⁵⁷Fe, ¹¹³Cd, ¹²⁹Xe | 1/2 | (1,2) | 0.36–0.65 (W2) |
| ⁹¹Zr | 5/2 | (2,3) | 0.48–0.59 |
| best generic choice | ≥ 17/2 | (Jg,Jm) = (1,2) | **0.58** |

Choose a volatile compound of an even-Z element with a dipole-allowed spin-orbit partner pair (many f-block coordination compounds qualify).

## 3. Laser and pulse requirements

| Parameter | Value | Note |
|---|---|---|
| Bandwidth | Ω/2π ≳ 5–10 GHz above the hyperfine spread (~1 GHz); **50 GHz–1 THz** typical of commodity ultrafast lasers | Pm(I>0) flat from Ω/2π ≈ 5 GHz (sim, `fig_alt_w1_omega.png`) |
| Pulse area | **2π ± 0.01 rad** on c_rms | Pm(I=0) = sin²(δ/2) ≈ 6e-4 at δ = 0.05 rad → keep δ ≤ 0.01 rad |
| Duration | t_p = 2π/Ω: 20 ps @ 50 GHz, 1 ps @ 1 THz | shorter t_p linearly lowers the collisional floor |
| Beam homogeneity | δI/I ≲ 0.5–1 % | residual Pm(I=0) ≈ (δI/I)² (MC: 4.9e-4 at 1%) |
| Detuning stability | σ_Δ/Ω ≲ 1e-3 | (σ/Ω)² residual |
| Source | mode-locked Ti:sapphire / Yb:YAG / fiber, 1 THz-class bandwidth, nJ–mJ, high rep rate | no narrowband requirement — the whole point |

## 4. Process flow (single pass)

1. Vaporize the compound in a gas cell at **1–10 torr**, room temperature (UF6 example: v_rel = 190 m/s).
2. Fire **one broadband 2π pulse** (section 3). Even-odd isotopologues end up in metastable m with Pm ≈ 0.5; even-even stay in g (Pm = 0).
3. **Separation step** (broadband, below the electronic gap): photoionize or dissociate the m-state population, or react it chemically; collect product. Both steps broadband → maps onto commercial ultrafast platforms (thin-disk oscillators 550 W, multi-pass amplifiers kW-class, fiber systems >10 kW).
4. Single-pass enrichment from natural ²³⁵U feed (0.7%): with Pcoll = n σd v_rel t_p ≈ 2×10⁻⁵ at 3 torr and 1 ps pulses → S ≈ 2×10⁴ → **xp ≈ 99.4%** (Eq. 2 of the paper, verified in `workaround.py` / `fig_workaround_enrichment.png`).

Cycle time is one pulse — the whole excite–separate cycle completes in ~ps–ns, orders of magnitude faster than the patented 10–100 ns dark-interval scheme.

## 5. Alternate designs (same repo, verified)

- **W2 RF-assisted:** optical π – RF π on the m-manifold hyperfine transition (exists only for I>0) – optical π, same phase. Pm(I>0) up to **0.65**, Pm(I=0) = 0 exactly for all RF parameters. Use if maximum trapping per pass is needed.
- **W3 cw CPT pumping:** cw broadband drive + spontaneous decay on an ng > nm transition (Jg > Jm): steady-state S_ss ~ 10⁹–10¹¹ (I>0 pumped into dark ground states, Pm(I=0) = 0.5 saturated). Use if a cw source + fast decay channel + in-cell ionization is acceptable.
- (Patented, **not** used here: π–τ–π† Ramsey echo.)

## 6. Verification / reproduction

```
python3 verify.py        # Table I, I=0 exactness, Fig 2a/2b, enrichment (results.json)
python3 workaround.py    # W1/W2/W3 trapping fractions (results_workaround.json)
python3 alt_study2.py    # W1 vs Omega full model (results_alt2.json, fig_alt_w1_omega.png)
.venv/bin/python crosscheck.py   # QuTiP 5.4.0 cross-check: max diff 5.6e-17
python3 mc_sim.py        # Monte-Carlo noise study (auto-uses torch/CUDA on a GPU box)
```

Expected headline numbers: Pm(I=0) = 0 exactly; Pm(I>0) = 0.46–0.59 (W1), ≤ 0.65 (W2); xp ≥ 99% single pass at 1–10 torr with ps pulses.

## 7. Engineering checklist

- [ ] molecule selection: volatile, paramagnetic, dipole pair, ΔJ = 0/±1, gap 0.1–1 eV, m-state lifetime ≫ cycle
- [ ] hyperfine spread A_HF known (sets minimum Ω and the 2π calibration via 6j coefficients, `wigner.py`)
- [ ] laser: broadband ultrafast, Ω/2π ≥ 50 GHz, area stabilization to ±0.01 rad (2π), beam top-hat δI/I ≤ 1%
- [ ] gas cell: 1–10 torr, temperature control, flow/collection
- [ ] separation stage: broadband photoionization/dissociation below the gap
- [ ] diagnostics: measure Pm(I=0) residual (should be ~10⁻⁴, set by δI/I) and Pm(I>0) (≈0.5)
- [ ] IP: FTO review against US 63/974,702 / 63/996,961 / 64/074,653 and family before deployment
- [ ] regulatory: IAEA/national licensing for any fissile-material enrichment

---
*CC BY-SA 4.0 — share and adapt with attribution; derivatives under the same license.*
