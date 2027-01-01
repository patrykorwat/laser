# Isotope phenomena map (stage 5, issue #47)

**Date:** 2027-01-01. Three evidence classes, never mixed: **LITERATURE** (measured/published,
ledger `w2/lifetime_validation/EVIDENCE_LEDGER.csv`), **MODEL** (output of this repo's code on
assumption inputs), **MISSING/UNKNOWN** (no source). Sources: ledger claim IDs; variant audits
`w1/MODEL_VS_DOCS_AUDIT.md` (#45), `w2/MODEL_VS_DOCS_AUDIT.md` (#44), `w3/SCIENCE_ASSESSMENT.md`
(#46), `w2/results_isotope_selectivity.json` (sel7, executed at `cb85d29`).

## 1. Literature-confirmed isotope-specific data (usable as inputs)

| Phenomenon | Value | Source (ledger) |
|---|---|---|
| U-235 ground ⁵L₆ (J=6, I=7/2) hyperfine A | −60.559(3) MHz | LIT-013, Opt. Lett. 4, 35 (1979) |
| U-235 ⁵L₆ quadrupole B | 4104.15(20) MHz | LIT-014, same + Gangrsky 1997 |
| U-235 ⁷M₇ 16900.386 cm⁻¹ A / B | −170.39(5) / 2630.5(5.6) MHz | LIT-015/017, Gangrsky Z. Phys. D 42 (1997) Table 1 (primary PDF, #24/#30) |
| U-235 ⁵K₅ 620.323 cm⁻¹ A | −68.3457 MHz | LIT-008, Opt. Lett. 4, 63 (1979) |
| U-235 ⁷L₆ 17362 cm⁻¹ A / B | −95.45 / 2843 MHz | LIT-022, Gangrsky 1997 |
| U-233 ⁵L₆ A / B | 131.33(10) / 3074.3(4.8) MHz | LIT-019, Gangrsky 1997 |
| U-233 ⁷M₇ A / B | +371.28(13) / 1980.1(6.1) MHz | LIT-018, Gangrsky 1997 (ratio −2.1790(10) cross-checked) |
| U I ⁷M₇ ~16900 cm⁻¹ radiative lifetime | 232 ± 25 ns | LIT-016, Ramanujam PRL 39, 1192 (1977) |
| U III isotope shifts ²³⁸U–²³⁵U: 591.313 nm / 586.045 nm / 610.497 nm | 921(3) / 417(6) / 392(12) mK (= 27.61(9) / 12.50(18) / 11.75(36) GHz total; normalized 9.20(3) / 4.17(6) / 3.92(12) GHz per unit ΔA; MS+FS not decomposed) | LIT-009/020/021, JOSA B 6, 2289 (1989) — **U III ion, NOT U I** (#26: never mix ionization stages) |
| U I high-lying lifetimes | various ns | LIT-002/003/004/010 (NIST ASD, Appl. Phys. B 109 (2013)) |
| FeH A(⁵⁷Fe) ≈ −136 MHz (QC computation), τ≈17 ns (TDA) | COMPUTATION, not measurement | CALC-001, `w1/mol_pipeline.py` |

Withdrawn/misassigned values kept as history only: LIT-006 (371.28 MHz ≠ U-235), LIT-011
(−68.3457 MHz = ⁵K₅ not ⁷M₇), LIT-012 (duplicate of LIT-016).

## 2. Model-level results per variant (assumption inputs; not physical evidence)

| Variant | Mechanism | Key model output | Status/caveat |
|---|---|---|---|
| W1 ps broadband 2π | single pulse, F-only vs full-M | F-only Pm(I>0)=0.43–0.65, xp≈99.36% — **refuted at full-M** (impulsive: nuclear spin spectator, zero selectivity) | `w1/results_fullM.json`; audit #45 |
| W1 ns hyperfine-resolved | 2π with H_hfs during pulse, stretched σ⁺ | selectivity survives; xp baseline 58.8% @τ=1 µs, collapses at 300 K Doppler/collisions/polarization impurity (one-at-a-time budget, not an upper bound) | `w1/results_robust.json`, `results_cooling.json`; #45 |
| W2 (time-independent RF coupling — #43) | π–RF–π same phase | abstract: Pm(I>0)=0.74–0.95, Pm(I=0)=0 exact (δ=0); atomic-U measured A/B: S≈2.5 @50 GHz/10 MHz RF, τ=232 ns | `w2/results_w2_fullM.json`, `results_atomic_U235.json`; #43/#44 |
| W2 isotope selectivity (sel7) | same W2 sequence, ²³⁵U vs ²³³U measured A/B | **S₂₃₅/₂₃₃ = 0.999 (Om50GHz) — indistinguishable from 1; 1.174 (OmA10) — a 17% model-level ratio contrast** at the U235-optimal point; neither is evidence of physical selectivity, and no significance is claimed (no uncertainty attached) | `w2/results_isotope_selectivity.json` (executed `cb85d29`); #43 caveat applies |
| W3 cw CPT steady state | dark states for ng>nm | Pm(I>0) suppressed below ~1e-9 (stored S_ss~10⁹–10¹¹ digits are LAPACK-floor-dependent, non-portable — do not quote) | `w3/results_w3.json`; #46/#48 — mechanism-level only |

## 3. Missing / unknown (no source — do not invent)

- Real U carrier molecule with measured A/B and metastable m (MISS-001/004); UF₆ excluded (closed shell).
- U I state with τ ≫ t_RF and strong g→m line (MISS-003); 232 ns ⁷M₇ is the only measured candidate and gives S≈2.5 in W2.
- Absolute transition strengths / Einstein A for any candidate line (#26); U I isotope shifts (only U III values exist — different ion).
- Branching ratios / quenching for real m states (#28).
- Experimental confirmation of any selectivity/purity number: **none exists** — all S/xp are in-model.

## 4. Reading rules

1. Only §1 rows may be quoted as physical data, with their ledger ID and ion stage (U I vs U III).
2. §2 numbers must carry their variant, commit, and model caveat (#43 for W2, F-only/full-M split for W1, steady-state for W3).
3. Shared code is only partial: the F-only paths (W1 `rf_assisted`-era scalars, W2 `rf_assisted.py`,
   all of W3) use `sim2605/sim.py`; the full-M W1 (`w1/full_M_model.py`) and full-M W2
   (`w2/robustness_w2.py`) are **separate implementations** with their own Hamiltonians. Shared
   assumptions (abstract systems, normalized couplings, |c|² branching) still mean cross-variant
   agreement corroborates the code, not the physics — but the shared-code claim must not be
   overstated across different implementations.
4. Device-level parameters stay under the EU 2021/821 export-control gate (`w2/TECHNICAL_FEASIBILITY.md` policy; `w1/DEVICE_BUILD.md` not for public release without review).
