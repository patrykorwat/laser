# ATOMIC_U235_SOURCE_AUDIT.md — level-by-level source table (issue #24/#30)

**License:** CC BY 4.0. Status: **audit in progress** — commit 3ccce32 used wrong A assignments;
its `results_atomic_U235*.json` are **withdrawn** (#27).

| Level (U I) | Energy | J | I (²³⁵U) | A (MHz) | B | τ | Source | Status |
|---|---|---|---|---|---|---|---|---|
| ⁵L°₆ ground | 0 cm⁻¹ | 6 | 7/2 | **−60.559 ± 0.003** | **4104.15 ± 0.20** | stable | Childs Opt. Lett. 4, 35 (1979); Gangrsky Table 1 | MEASUREMENT (LIT-013/014) |
| ⁵K₅ | 620.323 cm⁻¹ | 5 | 7/2 | −68.3457 | ? | ? | Childs Opt. Lett. 4, 63 (1979) DOI 10.1364/OL.4.000063 | MEASUREMENT (LIT-008) |
| ⁷M₇ | 16 900.386 cm⁻¹ | 7 | 7/2 | **−170.39 ± 0.05** | **2630.5 ± 5.6** | **232 ± 25 ns** | Ramanujam, PRL 39, 1192 (1977) (τ, LIT-016); Gangrsky, Z. Phys. D 42, 1–4 (1997) Table 1 (A,B; LIT-015/017) | all MEASUREMENT (#30 closed) |
| ⁷L₆ | 17 362 cm⁻¹ | 6 | 7/2 | −95.45 ± 0.77 | 2843 ± 38 | ? | Gangrsky Z. Phys. D 42 (1997) Table 1 | MEASUREMENT (235U); not used in W2 |

## Assignment errors found in 3ccce32 (now corrected in the ledger)

- `AgU = 0.37128 GHz` — actually U-233 ⁷M₇, not U-235 ground → replaced by −60.559 MHz.
- `AmU = −0.0683457 GHz` — actually U-235 ⁵K₅ (J=5), not ⁷M₇ → set to None (blocked) until #30.
- LIT-009 isotope shift 921(3) mK = **27.61(9) GHz** is **U III** 591.313 nm — must not be cited for U I (#26). (mK = millikayser = 10⁻³ cm⁻¹; an earlier "9.21 GHz" in this repo was a unit-conversion error. The normalized average 9.20(3) GHz per unit ΔA is NOT a mass-shift coefficient: the measured IS = MS + FS is not decomposed.)

## Rules (acceptance for #24)

Every ledger row: isotope, term symbol, level energy, J, I, ground/excited, value, unit,
uncertainty, source, evidence_type. Cross-checked by a second reader (#30).

## Second-reader verification attempt (issue #30, 2026-12-30) — SUPERSEDED by direct PDF transcription below

Independent re-check of A(7M7 16900.386 cm-1, 235U) and B constants, without relying on
the first transcription:

| Check | Result | Source |
|---|---|---|
| NIST ASD / NIST Handbook Table 5 (U I levels) | level 5f³6d7s7p 7M7 = 16900.386 cm-1 CONFIRMED; hyperfine A for this level in 235U NOT LISTED | physics.nist.gov/PhysRefData/Handbook/Tables/uraniumtable5_a.htm |
| Gangrsky et al., Z. Phys. D 42, 1-4 (1997), DOI 10.1007/s004600050325 | table not reliably transcribable from openly accessible snippets; PDF is paywalled | link.springer.com |
| Hyperfine-anomaly ratio A(233U)/A(235U) for 7M7 = -2.1722 (implies ~1% anomaly vs g_I ratio 0.4650(14)) | ratio confirmed in Safronova et al. arXiv:2204.13214 | arxiv.org/pdf/2204.13214 |
| 371.28 MHz | belongs to A(5L6 ground, 233U) per Childs et al. (osti.gov purl/20417720); NOT 7M7 of any isotope | osti.gov/etdeweb |
| Search-result snippets claiming "A(7M7,235U) = -60.559 MHz, B = 4104.15 MHz" | REJECTED as hallucinated merge: those are the 5L6 ground-235U values (LIT-013/LIT-014) | cross-check vs LIT-013/014 |

Conclusion (at the time): A(7M7, 235U) appeared **TBD** from open snippets — later resolved by direct PDF transcription (next section); the snippet-based value -109.6 MHz was erroneous
value. Best available constraint: A(235U,7M7) = A(233U,7M7) / (-2.1722), but A(233U,7M7)
itself is not available from open sources either. Mitigation already in place: the W2
sensitivity scan over A_m in [-200, -60.6] MHz (results_atomic_U235.json, d3ff4ab) shows weak
dependence of Pm on A_m, so the TBD does not dominate the model conclusion.
Status: VERIFIED-UNKNOWN (search trail above), not a measured value. Ledger LIT-015 updated.

## Direct PDF transcription (issue #30 CLOSED with primary source, 2026-12-30)

Source: Gangrsky et al., Z. Phys. D 42, 1-4 (1997), DOI 10.1007/s004600050325, Table 1 (p. 2), "this work":

| Level | E (cm-1) | A(233U) MHz | B(233U) MHz | A(235U) MHz | B(235U) MHz |
|---|---|---|---|---|---|
| 5L6o ground | 0 | 131.33(10) | 3074.3(4.8) | **-60.559(3)** | **4104.15(20)** |
| 7M7 | 16900 | **371.28(13)** | 1980.1(6.1) | **-170.39(5)** | **2630.5(5.6)** |
| 7L6 | 17362 | 207.71(41) | 2082.5(8.9) | -95.45(77) | 2843(38) |

Cross-refs listed in the same table for 7M7 A(235U): [1] -170.0(3), [11] -171.0(6), [12] -169.8(3).
Consistency: 371.28(13)/-170.39(5) = -2.1785 vs Table 3 ratio -2.1790(10) OK.
Correction vs earlier snippet-based guess: A(7M7,235U) is -170.39(5) MHz, NOT -109.6 MHz
(that value came from an unreliable secondary snippet and was rejected).
Ledger: LIT-013/LIT-014 (ground 5L6, 235U), LIT-015/LIT-017 (7M7, 235U), LIT-018 (7M7, 233U), LIT-006 (371.28 = 233U 7M7, wrong for 235U).
