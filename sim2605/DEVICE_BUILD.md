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

## 8. Device sketches and subsystem details

### 8.1 Assembly drawing — optical-table layout (DWG SIM2605-D1, scale 1:10, top view, dimensioned, title block)

![Device layout drawing](figs/device_schematic.png)

```
ULTRAFAST LASER ──► AREA CONTROL ──► BEAM SHAPING ──► [GAS CELL] ──► SEP. LASER ──► TOF/plates ──► COLLECTOR A (I>0 product)
Ti:sapph/Yb/fiber   2pi +-0.01 rad    top-hat w0=100um   1-10 torr        broadband < gap    extraction      COLLECTOR B (I=0 tails)
BW~1 THz, 1 kHz     dI/I <= 1%        Brewster windows    L=10 cm          delay 1-10 ns                     (pumped away)
     │                                                                                                          ▲
     └─ diagnostics: fluorescence Pm(I>0)~0.5, residual Pm(I=0)~1e-4, pressure, profiler, area meter ────────────┘
GAS HANDLING (vaporizer, MFC, feed) ──► cell ──► turbopumps + cold trap (base < 1e-6 torr)
```

### 8.2 Part drawing — gas cell (DWG SIM2605-D2, scale 1:2, front view + section A-A, hatched, dimensioned, title block) and timing (DWG SIM2605-D3)

![Gas cell part drawing](figs/device_cell.png)

![Timing diagram](figs/device_timing.png)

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
| Excitation laser | mode-locked Ti:sapphire / Yb:YAG / fiber; bandwidth ≥ 1 THz (Ω/2π ≥ 50 GHz suffices, sim flat from ~5 GHz over 1 GHz hyperfine spread); rep rate 1 kHz–1 MHz; pulse energy ≈ 16 nJ (1 ps, w0 = 100 µm, d = 1 D) – 0.3 mJ (20 ps); average power mW–W class |
| Area stabilization | calibrate 2π on c_rms = √(Σc²/n_ch) via 6j coefficients (`wigner.py`); hold 2π ± 0.01 rad (Pm(I=0) = sin²(δ/2) ≤ 1e-5) |
| Beam shaping | top-hat, w0 = 100 µm, δI/I ≤ 1 % (MC: residual Pm(I=0) ≈ 4.9e-4 at 1 %) |
| Gas cell | stainless steel, L = 10 cm, CaF2/BaF2 Brewster windows, P = 1–10 torr, 300 K, differential pumping to turbopumps, base < 1e-6 torr |
| Feed | volatile compound of the target even-Z element (e.g. UF6 at 0.7% ²³⁵U for the demo case); vaporizer + mass-flow control |
| Separation stage | second broadband pulse below the 0.1–1 eV gap, delayed 1–10 ns: photoionization or dissociation of the m-state (I>0) population |
| Ion optics | pulsed extraction plates / TOF; collector A = I>0 product, collector B = I=0 tails |
| Diagnostics | fluorescence imaging of Pm(I>0) ≈ 0.5, residual Pm(I=0) ≈ 10⁻⁴, pressure gauge, beam profiler, pulse-area meter |
| Throughput | V_int ≈ 3.1e-9 m³ at 3 torr → N ≈ 3e14 molecules/pulse; at 1 kHz ≈ 3e17 s⁻¹ ≈ **15 g/day (UF6)**; scales linearly with rep rate and cell length |
| Expected assay | S ≈ Pm(I>0)/Pm(I=0) ≈ 0.5/1e-4 ≈ 5e3 (limited by beam noise) → **xp ≈ 99%+ from 0.7% feed, single pass** (P·t_p budget: Pcoll ≈ 2e-5 at 3 torr, 1 ps) |

### 8.4 Laser subsystem — detailed requirements and commercial examples

**Requirements derived from the simulation** (`fig_alt_w1_omega.png`, `workaround.py`):

| Parameter | Requirement | Why |
|---|---|---|
| Spectral bandwidth | **≥ ~0.5 THz**; in wavelength terms (Δλ = λ²Δν/c): ≥ **1.1 nm @ 800 nm**, ≥ **1.8 nm @ 1030 nm**, ≥ **0.2 nm @ 343 nm** (0.5 THz ↔ ~880 fs transform-limited; any fs laser qualifies: 100 fs ⇒ ~4.4 THz ⇒ ~9.4 nm @ 800 nm) | impulsive regime: Ω/2π ≥ 5–50 GHz over a ~1 GHz hyperfine spread — Pm(I>0) flat, Pm(I=0)=0 exact for any Ω |
| Pulse energy @ w0 = 100 µm, d = 1 D | **≈ 1.6 nJ (100 fs) – 16 nJ (1 ps)** per pulse | E = ℏΩ/d ≈ 2e8 V/m ⇒ I ≈ 5e9 W/cm² × area × t_p |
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

---
*CC BY-SA 4.0 — share and adapt with attribution; derivatives under the same license.*
