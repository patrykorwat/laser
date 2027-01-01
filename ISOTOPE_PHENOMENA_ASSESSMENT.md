# ISOTOPE_PHENOMENA_ASSESSMENT.md — isotope-dependent phenomena vs method architectures (read-only assessment, v2)

**Date:** 2027-01-01. **Revision v2:** fixes the LIT-009 unit conversion (921(3) mK = 27.61(9) GHz,
not 9.21 GHz), separates ionization stages U I / U II / U III explicitly, splits physical phenomena
from method architectures, and closes with a ledger-linked evidence map. **Scope:** classification and
assessment only — no simulations run, no model built (no "W4"), no issue closed, no separation-process
mechanism or parameters discussed. Evidence classes follow `w2/lifetime_validation/EVIDENCE_LEDGER.csv`
conventions: MEASUREMENT / LITERATURE / MODEL_ASSUMPTION / MISSING; every claim below is linked to a
ledger claim_id where one exists. Complements, does not replace, `RESEARCH_STATUS.md`.

---

## 0. Ionization stages — do not mix

| Stage | Meaning | Data we hold in the ledger |
|---|---|---|
| **U I** | neutral uranium atom | working line 591.5385 nm (NIST: 5915.385 Å); hyperfine A/B for ²³⁵U and ²³³U in ⁵L°₆ and ⁷M₇ (LIT-013/014/015/017/018/019); τ = 232±25 ns for ⁷M₇ (LIT-016) |
| **U II** | singly charged ion | Sci. Rep. 14, 76975 (2024): ten transitions near 300 nm, isotope shifts ²³⁴U/²³⁵U vs ²³⁸U, improved A for ²³⁵U |
| **U III** | doubly charged ion | 591.313 nm isotope shift ²³⁸U–²³⁵U = 921(3) mK = 0.921(3) cm⁻¹ = **27.61(9) GHz** (LIT-009, Piyakis & Gagné, JOSA B 6, 2289 (1989), optogalvanic) |

**Rule (issue #26):** U I, U II and U III are different electronic systems. Isotope-shift values,
hyperfine constants and lifetimes must **never be transferred between stages**. (Unit note: in this
literature "mK" = millikayser = 10⁻³ cm⁻¹, 1 mK ≈ 29.979 MHz — not millikelvin. An earlier "9.21 GHz"
for LIT-009 in this repo was a conversion error; 9.20(3) GHz is the per-amu value, 27.61(9) GHz the total.)

---

## 1. Priority comparison (assessment, not a work order)

| Direction | Scientific potential | Risk | Assessment |
|---|---|---|---|
| Independent validation of W2/W3 against external data | High | Low–medium | **Best step now** — matches `RESEARCH_STATUS.md` §7 and open issues #6/#25/#26/#28; the pending 233U/235U run (`w2/atomic_isotope_selectivity.py`, `results_isotope_selectivity.json` PENDING) is exactly this |
| Spin-independent isotope shifts (mass + field shift) | High | Medium | **Most interesting new direction** — real measured data exist (§3 B/C); no new model needed to start |
| Molecular isotope effects | Medium–high | High | Interesting but uncertain; Makarov 2022 documents a theory–experiment gap; UF₆ excluded as carrier (MISS-001/004, #6) |
| Chemical isotope effects | Medium | High | Not prioritized |
| Plasma/electromagnetic separation methods | Area-dependent | Very high | Different research program (architecture, not phenomenon — see §4) |

---

## 2. Physical phenomena (the four isotope-dependent classes)

### Class A — Hyperfine interaction (spin-dependent; the W1–W3 mechanism)

- **Theory basis:** H_hfs = A I·J + B·[3(I·J)² + …] / [2I(2I−1)J(2J−1)]; implemented in `sim2605/sim.py` (`hq()` for B). Standard, solid.
- **Experimental evidence (MEASUREMENT):** Gangrsky et al., Z. Phys. D 42, 1–4 (1997) Table 1, transcribed from the primary PDF (#24/#30 closed): A/B for ²³⁵U, ²³³U in ⁵L°₆ and ⁷M₇ — LIT-013/014/015/017/018/019; Childs et al., Opt. Lett. 4, 35 (1979) — LIT-008/013; improved A for U II from Sci. Rep. 2024. Wrong-assignment rows LIT-006/LIT-011 are WITHDRAWN (history only).
- **Limitations:** measured for few levels of two isotopes only (#25 open); in W2/W3 models A/B are *inputs*, so model selectivity is not independent evidence for the physics.
- **Open questions:** A/B for other U I levels on a g→m line; B coverage (#25); ²³³U/²³⁵U ratio consistency (checked: 371.28/−170.39 = −2.1785 vs published −2.1790(10)).

### Class B — Mass shift (normal + specific), spin-independent

- **Theory basis:** normal mass shift (kinematic) + specific mass shift (electron correlation); separable from field shift via King plot when enough isotope pairs × transitions exist.
- **Experimental evidence:** for U the mass shift is the *minor* part of the total shift; the Sci. Rep. 2024 authors state their measured U II isotope shifts have **undetermined mass-shift contributions** — a live, documented open problem.
- **Limitations:** only three natural U isotopes exist (²³⁴U scarce at 0.0055 % and long-lived radioactive), which limits King-plot separation of the two atomic factors; SMS for a 92-electron system needs atomic-structure calculations with quantified error bars.
- **Open questions:** can mass vs field shift be separated for U with 3 isotopes × N transitions, and with what residual correlation? SMS predictions for the relevant U I / U II lines with uncertainties?

### Class C — Field shift (volume shift), spin-independent, dominant in uranium

- **Theory basis:** δν ∝ F·Δ⟨r²⟩ (electronic field-shift factor × change of mean-square charge radius). For Z=92 the field shift dominates and is GHz-scale — also what makes it experimentally accessible.
- **Experimental evidence (MEASUREMENT):** Sci. Rep. 14, 76975 (2024) — isotope shifts of 10 U II transitions for ²³⁴U and ²³⁵U w.r.t. ²³⁸U, vacuum wavelengths, stat+syst uncertainties; U III 591.313 nm: ²³⁸U–²³⁵U = 921(3) mK = **27.61(9) GHz** (LIT-009) — U III stage, see rule in §0.
- **Limitations:** extracting Δ⟨r²⟩ needs independent nuclear charge radii (muonic atoms / electron scattering) or a nuclear model with stated uncertainty; **U I isotope shifts for the 591.5385 nm working line are not yet in the ledger** — a concrete gap to close from NIST ASD / literature.
- **Open questions:** measured U I isotope shifts for candidate g→m transitions; U I ↔ U II consistency via King plot (different stages — compare *patterns*, never transfer values); higher-order field-shift corrections in U.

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

**Establishes (MEASUREMENT, U II stage):** (i) ten ionic transitions near 300 nm measured; (ii) isotope
shifts for ²³⁴U and ²³⁵U with respect to ²³⁸U for each transition; (iii) authors explicitly note
**undetermined mass-shift contributions**; (iv) the available number of isotopes was **insufficient for
the proposed King-plot analysis**.

**Does not establish:** it is not a direct confirmation of W2/W3 results, not a validation of any
separation scheme, and its values must not be transferred to U I or U III (§0, #26).

---

## 5. Evidence map (every row ledger-linked)

| Category | What we have | Ledger / artifact |
|---|---|---|
| **Experimental evidence** | U II isotope shifts, 10 transitions (Sci. Rep. 2024); U III 591.313 nm shift 27.61(9) GHz; hyperfine A/B for ²³⁵U/²³³U (Gangrsky 1997, Childs 1979); τ = 232±25 ns (⁷M₇) | LIT-008/009/013/014/015/016/017/018/019 |
| **Model assumptions** | Abstract (J_g,J_m,I) systems; normalized dipole (no absolute A, #26); single-channel decay with assumed branching (#28); Doppler width 300 K; 17.2 ns / 1 µs τ scan points; all `results_*.json` S/xp numbers | MODEL-001/002/003, CALC-001, `w2/ASSUMPTIONS.md` A1–A14, `w2/results_w2_fullM.json`, `w2/results_atomic_U235.json`, `w3/results_w3.json` |
| **Missing evidence** | Data for exactly the states/transitions used in the models: U I isotope shifts for the 591.5385 nm line; carrier with measured A + strong line + τ ≫ t_RF; absolute transition strength; branching ratios; B for unmeasured levels | MISS-001/002/003/004; open issues #6/#25/#26/#28; `results_isotope_selectivity.json` PENDING |

## 6. What isotope shifts do not establish

A detectable spectral difference between isotopes is **not** yet evidence of an effective separation:

1. it says nothing about selectivity S or enrichment xp under realistic Doppler/decay conditions — those
   are model-internal numbers until #6/#26/#28 close;
2. it does not identify a carrier or a separation step;
3. it does not, by itself, validate W2/W3 — the pending 233U/235U run on measured Gangrsky constants
   is the relevant test for the hyperfine mechanism, and U I isotope-shift data would be the
   complementary test for the spin-independent mechanism on the same level scheme;
4. an architecture proposal (e.g. MRLIS, §3) is not an experimental isotope effect.

## 7. Recommended order (endorsed)

1. **Independent validation of W2/W3** against external data — close or confirm #6/#25/#26/#28 with
   measurements, starting with the pending 233U/235U selectivity run.
2. **Spin-independent isotope shifts** — analysis of existing measured data (Sci. Rep. 2024 U II set,
   LIT-009 U III, NIST U I), King-plot separation of mass vs field shift, collection of U I shifts for
   candidate transitions. No new simulation model ("W4") required to start.
3. **Molecular isotope physics** — exploratory critical review (Makarov 2022) with explicit gap
   identification; only if a U carrier molecule with measured constants emerges (#6).

**Non-goals:** no enrichment-process mechanism, parameters, or feasibility claims; all S/xp numbers in
`w2/results_*.json` remain model-internal until priority 1 closes.
