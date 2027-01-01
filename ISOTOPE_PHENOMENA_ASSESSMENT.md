# ISOTOPE_PHENOMENA_ASSESSMENT.md — HISTORICAL (superseded by `ISOTOPE_PHENOMENA.md`, issue #47)

> **Status: historical snapshot (pre-sel7).** The pending 233U/235U run mentioned below is
> **COMPLETE**: `w2/results_isotope_selectivity.json` (executed at `cb85d29`) gives
> S₂₃₅/₂₃₃ = 0.999 (Om50GHz, indistinguishable from 1) and 1.174 (OmA10, 17% model-level ratio
> contrast; no significance claimed). See `ISOTOPE_PHENOMENA.md` for the current map.

# ISOTOPE_PHENOMENA_ASSESSMENT.md — isotope phenomena vs method architectures (read-only assessment, v3)

**Date:** 2027-01-01. **Baseline commit:** `50f0ff4`. **Revision v3:** adds the consolidated
spectroscopic-data-vs-models comparison table (§6); records the two additional U III isotope shifts from
Piyakis & Gagné (LIT-020/021) and the U II 2024 data set (LIT-023); terminology fix — the normalized
average per unit ΔA is **not** a mass-shift coefficient. **Revision v4:** King-plot linearity test
precised (≥3 *independent* isotope pairs — typically ≥4 isotopes with a common reference — × ≥2
transitions; impossible with the 3 natural U isotopes alone); U III level-assignment caveat (1989 Table 1
gives no energy levels, notably for 610.497 nm); W2 isotope-selectivity result recorded (Om50GHz
S₂₃₅/₂₃₃=0.999, negative, scoped to the tested variant) and the two "S" definitions disambiguated
(§6 rule 4). **Scope:** classification and assessment only —
no simulations run, no model built (no "W4"), no issue closed, no separation-process mechanism or
parameters discussed. Evidence classes follow `w2/lifetime_validation/EVIDENCE_LEDGER.csv` conventions:
MEASUREMENT / LITERATURE / MODEL_ASSUMPTION / MISSING; claims are linked to ledger claim_ids.
Complements, does not replace, `RESEARCH_STATUS.md`.

---

## 0. Ionization stages — do not mix

| Stage | Meaning | Data we hold in the ledger |
|---|---|---|
| **U I** | neutral uranium atom | working line 591.5385 nm (NIST: 5915.385 Å) between ⁵L°₆ (0 cm⁻¹, J=6) and ⁷M₇ (16900.386 cm⁻¹, J=7); hyperfine A/B for ²³⁵U and ²³³U in ⁵L°₆ and ⁷M₇ (LIT-013/014/015/017/018/019); ²³⁵U ⁷L₆ 17362 cm⁻¹ A/B (LIT-022); ²³⁵U ⁵K₅ 620.323 cm⁻¹ A (LIT-008); τ = 232±25 ns for ⁷M₇ (LIT-016) |
| **U II** | singly charged ion | Sci. Rep. 14, 76975 (2024): ten transitions near 300 nm from ground and first excited states; isotope shifts ²³⁴U/²³⁵U vs ²³⁸U; improved A for ²³⁵U (LIT-023) |
| **U III** | doubly charged ion | isotope shifts ²³⁸U–²³⁵U (Piyakis & Gagné, JOSA B 6, 2289 (1989), optogalvanic): 591.313 nm = 921(3) mK = **27.61(9) GHz** (LIT-009); 586.045 nm = 417(6) mK = **12.50(18) GHz** (LIT-020); 610.497 nm = 392(12) mK = **11.75(36) GHz** (LIT-021) |

**Rule (issue #26):** U I, U II and U III are different electronic systems. Isotope-shift values,
hyperfine constants and lifetimes must **never be transferred between stages**, and a measurement on a
U III line must never be juxtaposed with a U I model prediction as if they were the same transition.

**Level-assignment caveat (U III):** the 1989 Piyakis & Gagné Table 1 gives wavelengths and shifts only —
it does **not** assign energy levels to the lines (notably 610.497 nm). No U III energy levels are claimed
anywhere in this document; if level assignments are ever needed, they must come from a separately cited
source (e.g. the NIST U III line list), never inferred from the 1989 paper.

**Unit/terminology note:** in this literature "mK" = millikayser = 10⁻³ cm⁻¹ (1 mK ≈ 29.979 MHz), not
millikelvin. The measured isotope shift is a **sum**: δν_IS = δν_MS + δν_FS. Therefore the quantity
*27.61(9) GHz / ΔA=3 = 9.20(3) GHz per unit ΔA* is only a **normalized average shift** — it is **not** a
mass-shift coefficient, because dividing the total shift by ΔA does not decompose MS from FS. (An earlier
"9.21 GHz" for LIT-009 in this repo was a unit-conversion error.)

---

## 1. Priority comparison (assessment, not a work order)

| Direction | Scientific potential | Risk | Assessment |
|---|---|---|---|
| Independent validation of W2/W3 against external data | High | Low–medium | **Best step now** — matches `RESEARCH_STATUS.md` §7 and open issues #6/#25/#26/#28; the pending 233U/235U run (`w2/atomic_isotope_selectivity.py`, `results_isotope_selectivity.json` PENDING) is exactly this; consolidated in the table §6 |
| Spin-independent isotope shifts (mass + field shift) | High | Medium | **Most interesting new direction** — measured data exist (§3 B/C, §6); no new model needed to start |
| Molecular isotope effects | Medium–high | High | Interesting but uncertain; Makarov 2022 documents a theory–experiment gap; UF₆ excluded as carrier (MISS-001/004, #6) |
| Chemical isotope effects | Medium | High | Not prioritized |
| Plasma/electromagnetic separation methods | Area-dependent | Very high | Different research program (architecture, not phenomenon — see §4) |

---

## 2. Physical phenomena (the four isotope-dependent classes)

### Class A — Hyperfine interaction (spin-dependent; the W1–W3 mechanism)

- **Theory basis:** H_hfs = A I·J + B·[3(I·J)² + …] / [2I(2I−1)J(2J−1)]; implemented in `sim2605/sim.py` (`hq()` for B). Standard, solid.
- **Experimental evidence (MEASUREMENT):** Gangrsky et al., Z. Phys. D 42, 1–4 (1997) Table 1, transcribed from the primary PDF (#24/#30 closed): A/B for ²³⁵U, ²³³U in ⁵L°₆ and ⁷M₇ — LIT-013/014/015/017/018/019; ²³⁵U ⁷L₆ — LIT-022; Childs et al., Opt. Lett. 4, 35 (1979) — LIT-008/013; improved A for U II from Sci. Rep. 2024 (LIT-023). Wrong-assignment rows LIT-006/LIT-011 are WITHDRAWN (history only).
- **Limitations:** measured for few levels of two isotopes only (#25 open); in W2/W3 models A/B are *inputs*, so model selectivity is not independent evidence for the physics.
- **Open questions:** A/B for other U I levels on a g→m line; B coverage (#25); ²³³U/²³⁵U ratio consistency (checked: 371.28/−170.39 = −2.1790, matching the published −2.1790(10) within input rounding).

### Class B — Mass shift (normal + specific), spin-independent

- **Theory basis:** normal mass shift (kinematic) + specific mass shift (electron correlation); separable from field shift via King plot when enough isotope pairs × transitions exist.
- **Experimental evidence:** for U the mass shift is the *minor* part of the total shift; the Sci. Rep. 2024 authors state their measured U II isotope shifts have **undetermined mass-shift contributions** — a live, documented open problem. No ledger row decomposes MS vs FS for any uranium line yet.
- **Limitations:** a King-plot **linearity test** needs ≥3 *independent* isotope pairs (with one common
  reference isotope this typically means ≥4 isotopes) × ≥2 transitions. With 3 isotopes there are only
  2 independent pairs — the third pair follows from additivity of shifts — and two points always define
  a straight line, so **natural uranium alone (²³⁴/²³⁵/²³⁸) cannot test King-plot linearity**
  (²³⁴U is also scarce at 0.0055 % and long-lived radioactive). SMS for a 92-electron system needs
  atomic-structure calculations with quantified error bars.
- **Open questions:** can MS vs FS be separated for U with 3 isotopes × N transitions, and with what residual correlation? SMS predictions for the relevant U I / U II lines with uncertainties?

### Class C — Field shift (volume shift), spin-independent, dominant in uranium

- **Theory basis:** δν ∝ F·Δ⟨r²⟩ (electronic field-shift factor × change of mean-square charge radius). For Z=92 the field shift dominates and is GHz-scale — also what makes it experimentally accessible.
- **Experimental evidence (MEASUREMENT):** U III ²³⁸U–²³⁵U shifts on three lines: 27.61(9), 12.50(18), 11.75(36) GHz (LIT-009/020/021) — note the large line-to-line variation, i.e. transition-dependent electronic factor F; U II set of ten ~300 nm transitions (LIT-023). All are **total** shifts (MS+FS), none decomposed.
- **Limitations:** extracting Δ⟨r²⟩ needs independent nuclear charge radii (muonic atoms / electron scattering) or a nuclear model with stated uncertainty; **U I isotope shifts for the 591.5385 nm working line are not yet in the ledger** — a concrete gap to close from NIST ASD / literature.
- **Open questions:** measured U I isotope shifts for candidate g→m transitions; cross-stage consistency via King plot (compare *patterns*, never transfer values, §0); higher-order field-shift corrections in U.

### Class D — Molecular isotope effects

- **Theory basis:** vibrational/rotational shifts, Franck–Condon factors, kinetic isotope effects in IR/UV photochemistry.
- **Experimental evidence (LITERATURE):** Makarov, "Towards molecular laser separation of uranium isotopes", UFN 192:6, 569–608 (2022) = Phys. Usp. 65:6, 531–566 (2022) — ~50 years of molecular isotope spectroscopy/photochemistry (largely UF₆); the review itself documents a serious gap between theoretical proposals and reliable experimental efficiency data.
- **Limitations:** UF₆ is **excluded** as a W2 carrier (closed-shell 5f⁰; MISS-001/MISS-004, #6 OPEN); no U carrier molecule with measured A and a metastable state identified (CALC-001's 17.2 ns FeH value is a computation, not transferable).
- **Open questions:** any open-shell U molecule with measured hyperfine constants and metastable m state (the molecular side of #6)?

---

## 3. Method architectures (concepts — NOT phenomena)

These are *ways to exploit* isotope-dependent phenomena, not isotope effects themselves. Do not cite an
architecture as evidence for a physical effect, and vice versa.

| Architecture | Status | Note |
|---|---|---|
| Atomic laser spectroscopy / stepwise photoionization (AVLIS-type) | Established technique class | Exploits Classes A–C; requires the open W2/W3 validation items (#6/#26/#28) to become a concrete uranium scheme |
| Molecular laser spectroscopy / photochemistry | Established technique class | Exploits Class D; carrier problem unsolved here (#6, MISS-001/004) |
| **MRLIS** — multiresonant photoionization in an ultralarge optical cavity (Barr, Rochester, Budker, Raizen, Phys. Rev. Applied 24, 034081 (2025)) | **Proposal, not a verified method** | An *architecture* using resonant enhancement of cw photoionization; medical-isotope motivation. It is **not** a new independent isotope effect and **not** a demonstrated uranium separation technology |
| Plasma / electromagnetic separation | Separate program | Out of scope for this document |

## 4. What the 2024 Scientific Reports paper does — and does not — establish

**Establishes (MEASUREMENT, U II stage, LIT-023):** (i) ten ionic transitions near 300 nm measured;
(ii) isotope shifts for ²³⁴U and ²³⁵U with respect to ²³⁸U for each transition; (iii) authors explicitly
note **undetermined mass-shift contributions**; (iv) with only 3 natural isotopes there are only **2
independent isotope pairs**, so the proposed King-plot linearity test was **not possible** (it needs ≥3
independent pairs — typically ≥4 isotopes with a common reference — × ≥2 transitions).

**Does not establish:** it is not a direct confirmation of W2/W3 results, not a validation of any
separation scheme, and its values must not be transferred to U I or U III (§0, #26).

---

## 5. (reserved)

## 6. Consolidated comparison table — spectroscopic data vs W1–W3 models

One row per measured transition/system. **Stage column is mandatory**: never read a row across stages.
"Model agreement" refers to W1–W3 model usage, not to physical validation.

| Transition (levels) | Stage | Isotope pair | Isotope shift (measured ± unc) | Hyperfine A/B (measured) | MS/FS separated? | Model agreement with W1–W3 | Ledger |
|---|---|---|---|---|---|---|---|
| ⁵L°₆ (0 cm⁻¹, J=6) → ⁷M₇ (16900.386 cm⁻¹, J=7); line 591.5385 nm (NIST 5915.385 Å) | **U I** | ²³⁵U vs ²³³U (run pending); ²³⁸U shift **not in ledger (MISS)** | **not measured for U I in ledger — gap to close (NIST ASD)** | ²³⁵U: A_g=−60.559(3), B_g=4104.15(0.20), A_m=−170.39(5), B_m=2630.5(5.6) MHz; ²³³U: A_g=131.33(10), B_g=3074.3(4.8), A_m=371.28(13), B_m=1980.1(6.1) MHz; τ_m=232±25 ns (²³⁵U) | No | **Partial** — A/B/τ are inputs of the W2 atomic run (`results_atomic_U235.json`); spin contrast S(I>0/I=0)≈2.5 at τ=232 ns (model-internal), but **isotope contrast S(²³⁵/²³³)=0.999 at Om50GHz** (Pm 0.7298 vs 0.7309 at the ²³⁵U-optimal RF area, τ=232 ns) — **negative result for this variant**; OmA10 in progress | LIT-013/014/015/016/017/018/019 |
| ⁵K₅ 620.323 cm⁻¹ (J=5); 861.031 nm line | **U I** | ²³⁵U | not in ledger | A=−68.3457 MHz (²³⁵U) | No | **Unknown** — not used in W2; lifetime unmeasured (MISS-003) | LIT-008 |
| ⁷L₆ 17362 cm⁻¹ (J=6) | **U I** | ²³⁵U | not in ledger | A=−95.45(0.77), B=2843(38) MHz | No | **Not used** in any W1–W3 model | LIT-022 |
| 591.313 nm | **U III** | ²³⁸U–²³⁵U | **921(3) mK = 27.61(9) GHz** (normalized avg 9.20(3) GHz/ΔA — not a MS coefficient) | not in ledger for U III | No (MS+FS sum) | **Not applicable** — no W1–W3 model uses U III; must not be cited for U I (#26) | LIT-009 |
| 586.045 nm | **U III** | ²³⁸U–²³⁵U | **417(6) mK = 12.50(18) GHz** (avg 4.17(6) GHz/ΔA) | not in ledger | No | Not applicable (#26) | LIT-020 |
| 610.497 nm | **U III** | ²³⁸U–²³⁵U | **392(12) mK = 11.75(36) GHz** (avg 3.92(12) GHz/ΔA) | not in ledger | No | Not applicable (#26) | LIT-021 |
| ten transitions near 300 nm (ground + first excited states) | **U II** | ²³⁴U, ²³⁵U vs ²³⁸U | per-transition, stat+syst, in primary paper; authors: MS contributions undetermined; King plot not possible (too few isotopes) | improved A for ²³⁵U (in paper) | No | **Not applicable** — U II not used in W1–W3 (#26) | LIT-023 |
| abstract (J_g,J_m,I) systems of W2/W3 | — (model) | I=0 vs I>0 | model perturbation only (`w1/robustness.py`); combined run incl. isotope shift OPEN (`w2/THEORY.md`) | MODEL-002 inputs | n/a | Model-internal; no real transition attached | MODEL-001/002/003, `w2/ASSUMPTIONS.md` |

**Reading rules for this table:** (1) a U III/U II measurement and a U I model row never refer to the
same line — compare only within a stage; (2) no row currently has MS and FS separated — a King-plot
linearity test needs ≥3 *independent* isotope pairs per stage (with a common reference typically ≥4
isotopes) × ≥2 transitions, and the 3 natural U isotopes give only 2 independent pairs (additivity), so
this test is impossible with natural U alone; (3) "partial" model agreement means the measured constants
are model *inputs*, not independent confirmations; (4) two different "S" values circulate in the repo:
S≈2.5 in `results_atomic_U235.json` is the **spin contrast** Pm(I>0)/Pm(I=0) within ²³⁵U, while S=0.999
is the **isotope contrast** Pm(²³⁵U)/Pm(²³³U) at the ²³⁵U-optimal RF point — same τ=232 ns, different
quantities, **not a contradiction** (cross-check: Pm(U235)=0.7298 ≈ Pm(I>0)=0.729849 of the atomic run).

---

## 7. Evidence map (every row ledger-linked)

| Category | What we have | Ledger / artifact |
|---|---|---|
| **Experimental evidence** | U III isotope shifts on 3 lines (27.61(9)/12.50(18)/11.75(36) GHz); U II isotope-shift set (10 transitions); hyperfine A/B for ²³⁵U/²³³U (Gangrsky 1997, Childs 1979); τ = 232±25 ns (⁷M₇) | LIT-008/009/013/014/015/016/017/018/019/020/021/022/023 |
| **Model assumptions** | Abstract (J_g,J_m,I) systems; normalized dipole (no absolute A, #26); single-channel decay with assumed branching (#28); Doppler width 300 K; 17.2 ns / 1 µs τ scan points; all `results_*.json` S/xp numbers | MODEL-001/002/003, CALC-001, `w2/ASSUMPTIONS.md` A1–A14, `w2/results_w2_fullM.json`, `w2/results_atomic_U235.json`, `w3/results_w3.json` |
| **Missing evidence** | Data for exactly the states/transitions used in the models: U I isotope shifts for the 591.5385 nm line; carrier with measured A + strong line + τ ≫ t_RF; absolute transition strength; branching ratios; B for unmeasured levels | MISS-001/002/003/004; open issues #6/#25/#26/#28; isotope-selectivity run: Om50GHz complete (S=0.999, negative; JSON to be committed with the code SHA), OmA10 in progress |

## 8. What isotope shifts do not establish

A detectable spectral difference between isotopes is **not** yet evidence of an effective separation:

1. it says nothing about selectivity S or enrichment xp under realistic Doppler/decay conditions — those
   are model-internal numbers until #6/#26/#28 close;
2. it does not identify a carrier or a separation step;
3. it does not, by itself, validate W2/W3 — the pending 233U/235U run on measured Gangrsky constants
   is the relevant test for the hyperfine mechanism, and U I isotope-shift data would be the
   complementary test for the spin-independent mechanism on the same level scheme;
4. an architecture proposal (e.g. MRLIS, §3) is not an experimental isotope effect.

## 9. Recommended order (endorsed)

1. **Independent validation of W2/W3** against external data — close or confirm #6/#25/#26/#28 with
   measurements, starting with the 233U/235U selectivity run (Om50GHz complete: **S=0.999, a
   well-documented negative result for that variant**; OmA10 in progress); use §6 as the checklist.
2. **Spin-independent isotope shifts** — analysis of existing measured data (LIT-009/020/021 U III,
   LIT-023 U II, NIST U I), King-plot separation of MS vs FS where isotope/transition counts allow,
   collection of U I shifts for the 591.5385 nm line. No new simulation model ("W4") required to start.
3. **Molecular isotope physics** — exploratory critical review (Makarov 2022) with explicit gap
   identification; only if a U carrier molecule with measured constants emerges (#6).

**Non-goals:** no enrichment-process mechanism, parameters, or feasibility claims; all S/xp numbers in
`w2/results_*.json` remain model-internal until priority 1 closes.
