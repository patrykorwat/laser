# LIFETIME_EVIDENCE — provenance of every lifetime value used in this repo

**Rule:** a value may enter a simulation only with an explicit provenance tag. Tags:
`MEASUREMENT`, `LITERATURE`, `COMPUTATION` (with method), `MODEL_ASSUMPTION`. Never present a
`MODEL_ASSUMPTION` as experimental data.

| Value | Used in | Tag | Origin | Uncertainty |
|---|---|---|---|---|
| 17.2 ns | `w1/slow_pulse_decay.py`, `w2/robustness_w2.py` (τ=17.2 ns rows) | `COMPUTATION` (not measurement of the W2 state) | PySCF TDA radiative lifetime of the FeH A–X-like transition computed in `w1/mol_pipeline.py` (`results_mol.json`); FeH is a **different molecule** than any W2 carrier candidate | model error ~10% (H-atom A_HF calibration off by ~9.5%); **not transferable** to the W2 (J_g,J_m,I) system |
| 1 µs | `w1/*`, `w2/robustness_w2.py` (τ=1000 ns rows) | `MODEL_ASSUMPTION` | arbitrary "metastable-like" sensitivity point chosen because it is ≫ RF/optical pulse lengths | none — not a physical value |
| 1 ms, 1 s | `w1/separation_sim.py` scan | `MODEL_ASSUMPTION` | sensitivity scan endpoints | none |
| τ_rad of the actual W2 excited state | — | **MISSING** | no carrier molecule identified; UF₆ excluded (closed-shell 5f⁰) | — |
| τ_eff in a real environment | — | **MISSING** | no environment defined | — |

## Consequence for W2

The W2 sequence needs τ_m ≫ t_RF (50–68 ns at 10 MHz). Whether any real state satisfies
this is **unknown** — it is the central open question of W2-LIFETIME-VALIDATION. Choosing
τ = 1 µs in a simulation because it gives a good number is explicitly disallowed.
