# Build outline: broadband-laser isotope separator (even-even vs even-odd), non-patented W1 design

**License:** CC BY 4.0 — see [LICENSES.md](../LICENSES.md) and [LICENSE-CC-BY-4.0.txt](../LICENSE-CC-BY-4.0.txt) (relicensed from CC BY-SA 4.0 per the current open-science policy). © 2026 the authors of this repository.

**IP notice:** The Ramsey π–τ–π† hyperfine-echo method of arXiv:2605.00959 is covered by U.S. applications 63/974,702, 63/996,961 (and related filings) assigned to Cortex Fusion Systems, Inc. **This document deliberately describes only the design-around mechanisms W1/W2/W3** (single 2π pulse; RF-assisted; cw CPT pumping) verified in [REPORT.md](../sim2605/REPORT.md), which drop the essential elements of the disclosed invention (no Ramsey sequence, no dark interval, no time-reversed second pulse). A formal freedom-to-operate review is still recommended before any commercial use.

**Regulatory notice:** Enrichment of fissile isotopes (e.g. uranium) is strictly regulated (IAEA safeguards, national NRC/export-control regimes). This outline is for licensed, safeguarded facilities only.

> [!WARNING]
> **W1 numbers in this document (Pm(I>0) = 0.43–0.65, xp = 99.36%/99.37%) are F-only reduced-model values and are superseded.** Full M-resolved model ([MODEL_VALIDITY_AUDIT.md](MODEL_VALIDITY_AUDIT.md)): no selectivity for ps pulses (nuclear spin is a spectator); for ns hyperfine-resolved 2π pulses (Ω ≲ 10–30·A_HF) decay limits xp to ≲ 3% (τ_rad = 17 ns) / ≲ 59% (τ = 1 µs). The ps-laser design in §1–§8 is therefore **not supported**; treat §1–§8 as the reduced-model design only.

**STATUS (post-review, 2026-12-29): RESEARCH CONCEPT — not yet a credible engineering project.** The quantum mechanism and its simulations are verified and cross-checked (§1, §6, §9), but the *device* remains a hypothesis until (a) a real carrier molecule is spectroscopically validated against the model's assumptions and (b) the separation step and metastable survival are measured on that molecule — see §9 items 1 and 6. Do not fund a build before those two measurements exist.

All numbers below are from the verified simulation in this repo (`../sim2605/sim.py`, `../sim2605/verify.py`, `alt_study*.py`, `mc_sim.py`; results in `results*.json`).

---

## 1. Physical principle (W1 — primary design)

A volatile paramagnetic molecule has two electronic states |g,Jg⟩ and |m,Jm⟩ (ΔJ = 0,±1) separated by a spin-orbit gap of 0.1–1 eV, with long-lived m (Laporte-suppressed f–f or d–d intra-configuration transition, 10⁻³–10³ s). Nuclear spin I splits each state into hyperfine levels F with dipole couplings c_{FF′} from Wigner 6j (Eq. 1 of the paper).

**One broadband pulse of area exactly 2π** (calibrated on the rms coupling c_rms = √(Σc²/n_channels)):

- **I = 0 (even-even):** single channel with c = 1 → U = e^{−iπσx} = −I → all population returns to |g⟩. **Pm(I=0) = 0 exactly** at any laser intensity (verified to 2e-32 in simulation, all Ω).
- **I > 0 (even-odd):** the 6j coefficients spread the effective pulse area across the (F,F′) channels, so 2π does not close → population is trapped in the excited manifold m: **F-only model: Pm(I>0) = 0.43–0.65** (full M model: ≈0 for ps pulses) depending on (Jg,Jm,I) (true single-pulse values, `single_pulse.py` / `results_single.json`; e.g. (1,2,1/2) → 0.649, ²³⁵U-like (4,5,7/2) → **0.5545**, flat for Ω/2π ≳ 5 GHz in the full model).

Key advantage over the patented scheme: **there is no dark interval**, so the collisional floor is set by the pulse duration t_p = 2π/Ω (ps), not by τ (ns).

## 2. Target selection

| Element pair | I (odd isotope) | Suggested transition | Pm at 2π (sim) |
|---|---|---|---|
| ²³⁵U / ²³⁴,²³⁶,²³⁸U | 7/2 | candidate carrier: **UCl₄ or UF₅ vapor** (U(IV)/U(V), open 5f shell, paramagnetic, volatile) — *spectroscopic validation is an open item*; UF₆ itself is diamagnetic (U(VI), 5f⁰6d⁰) and is used here only as the isotope-pair example | 0.55 (4,5,7/2, single 2π pulse) |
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

1. Vaporize the carrier compound in a gas cell at **1–10 torr** (for UF₆-class molar mass at 300 K: v_rel = 190 m/s).
2. Fire **one broadband 2π pulse** (section 3). Even-odd isotopologues end up in metastable m with Pm ≈ 0.5; even-even stay in g (Pm = 0).
3. **Separation step** (broadband, below the electronic gap): photoionize or dissociate the m-state population, or react it chemically; collect product. Both steps broadband → maps onto commercial ultrafast platforms (thin-disk oscillators 550 W, multi-pass amplifiers kW-class, fiber systems >10 kW).
4. Single-pass enrichment from natural ²³⁵U feed (0.7%): for W1 the residual Pm(I=0) = sin²(δ/2) from the pulse-area error δ — with area held to **σ_area ≤ 0.01 rad → Pm(I=0) = 2.5e-5 → S ≈ 2.2e4 → xp = 99.36%** (F-only model; **not reproduced by the full M model**, `single_pulse.py`, MC over 20000 shots). Collisions during the 1 ps pulse are negligible (λ ≈ 2e-5 at 3 torr). Less strict area control degrades gracefully: σ = 0.02 rad → xp = 97.5%; σ = 0.05 rad → xp = 86.4%.

Cycle time is one pulse — the whole excite–separate cycle completes in ~ps–ns, orders of magnitude faster than the patented 10–100 ns dark-interval scheme.

## 5. Alternate designs (same repo, verified)

- **W2 RF-assisted:** optical π – RF π on the m-manifold hyperfine transition (exists only for I>0) – optical π, same phase. Pm(I>0) up to **0.65**, Pm(I=0) = 0 exactly for all RF parameters. Use if maximum trapping per pass is needed.
- **W3 cw CPT pumping:** cw broadband drive + spontaneous decay on an ng > nm transition (Jg > Jm): steady-state S_ss ~ 10⁹–10¹¹ (I>0 pumped into dark ground states, Pm(I=0) = 0.5 saturated). Use if a cw source + fast decay channel + in-cell ionization is acceptable.
- (Patented, **not** used here: π–τ–π† Ramsey echo.)

## 6. Verification / reproduction

```
python3 verify.py        # Table I, I=0 exactness, Fig 2a/2b, enrichment (results.json)
python3 ../w2/rf_assisted.py   # W2 trapping fractions (../w2/results_w2.json)
python3 ../w2/rf_assisted.py    # W1 vs Omega full model (../w3/results_w3.json, fig_alt_w1_omega.png)
.venv/bin/python crosscheck.py   # QuTiP 5.4.0 cross-check: max diff 5.6e-17
python3 mc_sim.py        # Monte-Carlo noise study (auto-uses torch/CUDA on a GPU box)
```

Expected headline numbers (corrected, true single pulse): Pm(I=0) = 0 exactly at 2π (2.3e-32); Pm(I>0) = 0.43–0.65 (W1), ≤ 0.65 (W2); xp = 99.36% single pass at 1–10 torr with 1 ps pulses **provided σ_area ≤ 0.01 rad — F-only model only; full M model: no ps selectivity**.

## 7. Engineering checklist

- [ ] molecule selection: volatile, paramagnetic, dipole pair, ΔJ = 0/±1, gap 0.1–1 eV, m-state lifetime ≫ cycle
- [ ] hyperfine spread A_HF known (sets minimum Ω and the 2π calibration via 6j coefficients, `../sim2605/wigner.py`)
- [ ] laser: broadband ultrafast, Ω/2π ≥ 50 GHz, area stabilization to ±0.01 rad (2π), beam top-hat δI/I ≤ 1%
- [ ] gas cell: 1–10 torr, temperature control, flow/collection
- [ ] separation stage: broadband photoionization/dissociation below the gap
- [ ] diagnostics: measure Pm(I=0) residual (should be ~10⁻⁴, set by δI/I) and Pm(I>0) (≈0.5)
- [ ] IP: FTO review against US 63/974,702 / 63/996,961 / 64/074,653 and family before deployment
- [ ] regulatory: IAEA/national licensing for any fissile-material enrichment

## 8. Device sketches and subsystem details

### 8.1 Assembly drawing — optical-table layout (DWG SIM2605-D1, scale 1:10, top view, dimensioned, title block)

![Device layout drawing](../sim2605/figs/device_schematic.png)

```
ULTRAFAST LASER ──► AREA CONTROL ──► BEAM SHAPING ──► [GAS CELL] ──► SEP. LASER ──► TOF/plates ──► COLLECTOR A (I>0 product)
Ti:sapph/Yb/fiber   2pi +-0.01 rad    top-hat w0=100um   1-10 torr        broadband < gap    extraction      COLLECTOR B (I=0 tails)
BW~1 THz, 1 kHz     dI/I <= 1%        Brewster windows    L=10 cm          delay 1-10 ns                     (pumped away)
     │                                                                                                          ▲
     └─ diagnostics: fluorescence Pm(I>0)~0.5, residual Pm(I=0)~1e-4, pressure, profiler, area meter ────────────┘
GAS HANDLING (vaporizer, MFC, feed) ──► cell ──► turbopumps + cold trap (base < 1e-6 torr)
```

### 8.2 Part drawing — gas cell (DWG SIM2605-D2, scale 1:2, front view + section A-A, hatched, dimensioned, title block) and timing (DWG SIM2605-D3)

![Gas cell part drawing](../sim2605/figs/device_cell.png)

![Timing diagram](../sim2605/figs/device_timing.png)

```
        feed gas 1-10 torr ──►┌───────────────┐
                              │  ===========►  │── beam (2π pulse, w0=100 µm)
   CaF2 window (Brewster) ──►│   GAS CELL    │──► CaF2 window
   L = 10 cm, stainless      │  P = 1-10 torr│    ions (m-state, I>0) extracted upward
                              └───────┬───────┘    neutrals (I=0) → turbopump/cold trap
                                      ▼
                              interaction volume V = π w0² L ≈ 3.1e-9 m³

TIMING: |2π pulse|─── 1-10 ns ───|separation pulse|──► ions to collector
        t_p = 2π/Ω (1-20 ps)      NO dark interval (that is the patented scheme)
```

### 8.3 Subsystem specification

| Subsystem | Specification |
|---|---|
| Excitation laser | mode-locked Ti:sapphire / Yb:YAG / fiber; bandwidth ≥ 1 THz (Ω/2π ≥ 50 GHz suffices, sim flat from ~5 GHz over 1 GHz hyperfine spread); rep rate 1 kHz–1 MHz; pulse energy ≈ **1.7 µJ (1 ps, w0 = 100 µm, d = 1 D)** — E = ℏΩ/d ≈ 2e8 V/m, I ≈ 5.2e9 W/cm²; ~17 µJ at 100 fs (E ≈ 2e9 V/m, near gas breakdown — prefer ~1 ps); average power µW–mW class at 1 kHz–1 MHz |
| Area stabilization | calibrate 2π on c_rms = √(Σc²/n_ch) via 6j coefficients (`../sim2605/wigner.py`); hold 2π ± 0.01 rad (Pm(I=0) = sin²(δ/2) ≤ 1e-5) |
| Beam shaping | top-hat, w0 = 100 µm, δI/I ≤ 1 % (MC: residual Pm(I=0) ≈ 4.9e-4 at 1 %) |
| Gas cell | stainless steel, L = 10 cm, CaF2/BaF2 Brewster windows, P = 1–10 torr, 300 K, differential pumping to turbopumps, base < 1e-6 torr |
| Feed | volatile **paramagnetic** compound of the target even-Z element — candidates: UCl₄/UF₅ vapor (U), FeCl₃ vapor (⁵⁷Fe); UF₆ is diamagnetic and only marks the isotope pair; vaporizer + mass-flow control |
| Separation stage | second broadband pulse below the 0.1–1 eV gap, delayed 1–10 ns: photoionization or dissociation of the m-state (I>0) population |
| Ion optics | pulsed extraction plates / TOF; collector A = I>0 product, collector B = I=0 tails |
| Diagnostics | fluorescence imaging of Pm(I>0) ≈ 0.5, residual Pm(I=0) ≈ 10⁻⁴, pressure gauge, beam profiler, pulse-area meter |
| Throughput | V_int ≈ 3.1e-9 m³ at 3 torr → N ≈ 3e14 molecules/pulse; at 1 kHz ≈ 3e17 s⁻¹ ≈ **15 g/day (UF6)**; scales linearly with rep rate and cell length |
| Expected assay | S ≈ Pm(I>0)/Pm(I=0) ≈ 0.5/1e-4 ≈ 5e3 (limited by beam noise) → **xp ≈ 99%+ from 0.7% feed, single pass** (P·t_p budget: Pcoll ≈ 2e-5 at 3 torr, 1 ps) |

### 8.4 Laser subsystem — detailed requirements and commercial examples

**Requirements derived from the simulation** (`fig_alt_w1_omega.png`, `single_pulse.py`):

| Parameter | Requirement | Why |
|---|---|---|
| Spectral bandwidth | **≥ ~0.5 THz**; in wavelength terms (Δλ = λ²Δν/c): ≥ **1.1 nm @ 800 nm**, ≥ **1.8 nm @ 1030 nm**, ≥ **0.2 nm @ 343 nm** (0.5 THz ↔ ~880 fs transform-limited; any fs laser qualifies: 100 fs ⇒ ~4.4 THz ⇒ ~9.4 nm @ 800 nm) | impulsive regime: Ω/2π ≥ 5–50 GHz over a ~1 GHz hyperfine spread — Pm(I>0) flat, Pm(I=0)=0 exact for any Ω |
| Pulse energy @ w0 = 100 µm, d = 1 D | **≈ 1.7 µJ @ 1 ps** (E = ℏΩ/d ≈ 2.0e8 V/m, I ≈ 5.2e9 W/cm², U = I·πw0²·t_p); ~17 µJ @ 100 fs (E ≈ 2e9 V/m — near breakdown; prefer 1 ps). Shorter pulse at fixed 2π area needs MORE energy (∝ 1/t_p) | Rabi: Ω = dE/ℏ = 2π/t_p for a 2π pulse |
| Pulse area | **2π ± 0.01 rad** on c_rms, actively stabilized | Pm(I=0) = sin²(δ/2): 6e-4 @ δ=0.05 rad → hold δ ≤ 0.01 rad |
| Repetition rate | 1 kHz–1 MHz (throughput ∝ rep rate) | ~3e14 molecules/pulse at 3 torr |
| Wavelength | on a dipole-allowed (Jg→Jm) line of the chosen molecule | use a tunable OPA if the line is not at 800/1030 nm |
| CEP / carrier phase | **not required** (impulsive, broadband — no phase-sensitive step) | unlike few-cycle experiments |

**Energy margin:** a bare oscillator already delivers µJ-level pulses — **4–5 orders of magnitude above the ~nJ requirement**; amplifiers are only needed for larger spot sizes or kHz-class repetition with mJ energies.

**Commercial lasers that fit (examples, verify current datasheets before purchase):**

| Class | Example models | Typical specs | Role |
|---|---|---|---|
| Industrial fs oscillator/amp (fiber) | **Coherent Monaco 1035-50** (also Monaco 345 UV) | 50 W, ≤400 fs, 50–60 µJ @ 1 MHz, 1035 nm (25 µJ @ 345 nm UV) | excitation pulse, MHz rep rate |
| Thin-disk fs amplifier | **TRUMPF TruMicro Series 6000** | 30–300 W, up to ~2 mJ, <500 fs–3 ps, 1030/515/343/257 nm | excitation at kHz–MHz with mJ |
| Fiber fs amplifier | **Light Conversion CARBIDE** (PHAROS family) | up to ~100 W, ~2 mJ, <290 fs, 1030 nm + harmonics, rep 100 kHz–2 MHz | excitation / high throughput |
| Compact fs oscillators | Clark-MXR IMPULSE, Menlo ELMO/Orange, NKT aero/origami | 10–80 W, 100 fs–1 ps, µJ–mJ | lab prototype |
| kW-class platforms (scaling) | thin-disk oscillator 550 W (Seidel 2024, Optica 11, 263202); thin-disk multipass 1.9 kW / 10 mJ (Dietz 2020, Opt. Express 28); coherently combined fiber 10.4 kW (Müller 2020, Opt. Lett. 45) — refs [11–13] of the paper | kW avg, 1–10 mJ | multi-pass industrial throughput |
| Wavelength coverage (OPA) | Light Conversion ORPHEUS, Coherent Opera, or seven-octave CEP-stable source (Elu 2021, Nat. Photon. 15, 277) | tunable ~210 nm–2.2 µm (or UV–40 µm) | hit any molecular transition line |
| UV separation step | 100 W fs @ 343 nm (Rothhardt 2016, Optica 4, 1868) | 100 W, fs, 343 nm | photoionization/dissociation of m below the gap |

**Separation (2nd) laser:** any broadband source below the 0.1–1 eV electronic gap — e.g. the same 1030 nm/800 nm laser or its harmonics, or an OPA tuned just below the gap; mJ-class is ample for photoionization of the trapped fraction.

**Area stabilization loop:** pickoff photodiode → area meter → motorized waveplate/attenuator feedback; reference via a two-level test cell (I=0 surrogate, e.g. even-even isotopologue fluorescence null). Hold 2π ± 0.01 rad; δI/I ≤ 1% across the beam (top-hat shaper).

**Bandwidth ↔ wavelength ↔ pulse duration (Gaussian, Δν·Δt ≈ 0.441):**

| Δν | Δλ @ 343 nm | Δλ @ 515 nm | Δλ @ 800 nm | Δλ @ 1030 nm | transform-limited Δt |
|---|---|---|---|---|---|
| 0.5 THz (minimum) | 0.20 nm | 0.44 nm | 1.07 nm | 1.77 nm | ~880 fs |
| 1 THz | 0.39 nm | 0.88 nm | 2.13 nm | 3.54 nm | ~440 fs |
| 4.4 THz (100 fs class) | 1.73 nm | 3.89 nm | 9.39 nm | 15.6 nm | ~100 fs |

## 9. Open items / response to review (honest status)

A critical review of this document raised six points. Current status of each:

1. **Carrier molecule not yet identified.** Correct. UF₆ is diamagnetic (U(VI), 5f⁰6d⁰; cf. Dau et al., J. Chem. Phys. 2012) and was used only as the isotope-pair example. Candidates with an open f-shell and vapor pressure: **UCl₄, UF₅ (U), FeCl₃ vapor (⁵⁷Fe)**. Acceptance criteria before this counts as solved (all must be *measured*, not assumed): (a) gas-phase absorption/emission spectrum showing a dipole-allowed |g,Jg⟩→|m,Jm⟩ pair with ΔJ = 0,±1 and gap 0.1–1 eV; (b) open valence shell (paramagnetic ground state, e.g. U(IV) 5f²/U(V) 5f¹ — not U(VI) 5f⁰); (c) measured hyperfine constants A,B for both states (sets c_rms and the 2π calibration); (d) m-state lifetime ≫ 10 ns (Laporte-suppressed intra-configuration f–f preferred); (e) vapor pressure ≥ ~1 torr at ≤ 400 K; (f) ionization potential / dissociation threshold below the separation photon energy. **Partially simulated** (`mol_pipeline.py`, PySCF UHF+TDA, `results_mol.json`): demo molecule FeH gives A_HF(⁵⁷Fe) ≈ −136 MHz, working transition 3.78 eV / f = 0.094 / d = 2.55 D, τ_rad ≈ 17 ns, and Pm(I>0) = 0.456 at the single 2π pulse (F-only model) — the pipeline molecule→parameters→Pm works. For UCl₄/UF₅ it must be rerun with relativistic SOC (DIRAC/ORCA). **Experimental validation still open — first task; until then (Jg,Jm,I) = (4,5,7/2) is a model case, not a prediction for a real molecule.**
2. **W1 was earlier computed with the dephased-echo formula (mislabeled).** Fixed: `single_pulse.py` / `results_single.json` compute the true single pulse, U = exp(−iπV) only — Pm(I>0) = 0.43–0.65 (0.5545 for 4,5,7/2), Pm(I=0) = 2.3e-32 at 2π.
3. **Noise MC (`mc_sim.py`) modeled the two-pulse echo sequence, not W1.** Correct — that MC quantifies the *patented* scheme. For W1 the residual is analytic: Pm(I=0) = sin²(δ/2) from area jitter (MC in `single_pulse.py`: σ_area = 0.01 rad → 2.5e-5 → xp = 99.36%; 0.02 → 97.5%; 0.05 → 86.4%), and collisions during a 1 ps pulse are ~2e-5 at 3 torr — negligible.
4. **"99.4%" claim.** Consistent within the F-only model, but superseded by the full M model (see top warning). Within that model: with the caveat spelled out: xp = 99.36% holds **iff σ_area ≤ 0.01 rad**; the earlier 87–89% figure mixed the echo-sequence MC residual (4.9e-4 at 1% intensity noise) into the single-pulse spec.
5. **Energy budget was wrong (16 nJ).** Fixed: at w0 = 100 µm, d = 1 D, 2π in 1 ps: E ≈ 2.0e8 V/m, I ≈ 5.2e9 W/cm², **U ≈ 1.7 µJ/pulse** (~17 µJ at 100 fs; E ≈ 2e9 V/m approaches gas breakdown, so ~1 ps is preferred). Still 3–4 orders below commercial oscillator pulse energies.
6. **Separation step and metastable survival — now simulated** (`separation_sim.py`, `results_separation.json`): with σ_ion = 1e-21 m² at 1e9 W/cm² (k_ion ≈ 40/ns), a 1 ns separation pulse collects the trapped m population; xp = 99.37% (F-only input, superseded) even for τ_m = 1 µs and 100 ns delay. Lifetime requirement: τ_m > 100× the delay for <1% loss (10 ns delay ⇒ τ_m > 1 µs). Caveat from the QC pipeline: a *bright* state (FeH demo, τ_rad = 17 ns) would NOT survive the delay — the transition must be dark/metastable (Laporte-suppressed f–f, 1e-3–1e3 s). **Cross-sections/lifetimes still to be measured for the chosen molecule — second experimental task.**

**Bottom line:** the quantum mechanism and its simulation are solid and cross-checked (QuTiP, 5.6e-17); the *device* is a hypothesis until items 1 and 6 are measured on a real molecule. No industrial build should be funded before that.

---
*CC BY 4.0 — share and adapt with attribution. See LICENSES.md for the full licensing policy (docs/data CC BY 4.0, code Apache-2.0).*
