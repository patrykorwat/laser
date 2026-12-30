# ATOMIC_U235_SOURCE_AUDIT.md — level-by-level source table (issue #24/#30)

**License:** CC BY 4.0. Status: **audit in progress** — commit 3ccce32 used wrong A assignments;
its `results_atomic_U235*.json` are **withdrawn** (#27).

| Level (U I) | Energy | J | I (²³⁵U) | A (MHz) | B | τ | Source | Status |
|---|---|---|---|---|---|---|---|---|
| ⁵L°₆ ground | 0 cm⁻¹ | 6 | 7/2 | **−60.559 ± 0.003** | nonzero | stable | Opt. Lett. 4, 35 (laser-rf); Gerstenkorn–Luc (B) | MEASUREMENT (LIT-013/014) |
| ⁵K₅ | 620.323 cm⁻¹ | 5 | 7/2 | −68.3457 (per review; verify in #30) | ? | ? | LA-UR-24-33228; NIST U I tables | LITERATURE, value to re-verify |
| ⁷M₇ | 16 900.386 cm⁻¹ | 7 | 7/2 | in Gangrsky table — **TBD (#30)** | ? | **232 ± 25 ns** | Ramanujam, PRL 39, 1192 (1977) (τ); Gangrsky, Z. Phys. D 42, 1–4 (1997) (A,B) | τ MEASUREMENT (LIT-016); A pending |
| ⁷L₆ | 17 362 cm⁻¹ | 6 | 7/2 | in Gangrsky table — TBD | ? | ? | Gangrsky Z. Phys. D 42 (1997) | LITERATURE, pending |

## Assignment errors found in 3ccce32 (now corrected in the ledger)

- `AgU = 0.37128 GHz` — actually U-233 ⁷M₇, not U-235 ground → replaced by −60.559 MHz.
- `AmU = −0.0683457 GHz` — actually U-235 ⁵K₅ (J=5), not ⁷M₇ → set to None (blocked) until #30.
- LIT-009 isotope shift 9.21 GHz is **U III** 591.313 nm — must not be cited for U I (#26).

## Rules (acceptance for #24)

Every ledger row: isotope, term symbol, level energy, J, I, ground/excited, value, unit,
uncertainty, source, evidence_type. Cross-checked by a second reader (#30).
