# W2 — ASSUMPTIONS.md (every model assumption, tagged)

**License:** CC BY 4.0. Tags: `MODEL_ASSUMPTION` / `COMPUTATION` / `LITERATURE` / `MEASUREMENT`.
Nothing tagged MODEL_ASSUMPTION may be presented as physical data.

| # | Assumption | Value | Tag | Consequence if wrong |
|---|---|---|---|---|
| A1 | Single (J_g, J_m) pair | (4,5,·) etc. | MODEL_ASSUMPTION | rotational structure changes couplings |
| A2 | Stretched initial state M=+J_g, σ⁺ | — | MODEL_ASSUMPTION | generic polarization kills selectivity (W1 lesson, `results_msub.json`) |
| A3 | Unpolarized nuclear spin | ρ_I = 1/(2I+1) | MODEL_ASSUMPTION | hyperfine coherences differ |
| A4 | A_g = 30 MHz, A_m = 25 MHz | 0.03/0.025 GHz | MODEL_ASSUMPTION | Ω/A scale, all hyperfine-resolved rows |
| A5 | Optical Rabi Ω/2π = 50 GHz (or Ω/A=10) | — | MODEL_ASSUMPTION | t_pi, Doppler tolerance |
| A6 | RF operator = I_x on m, unit-rms; rf_area dimensionless | — | MODEL_ASSUMPTION | no physical RF calibration exists |
| A7 | RF frequency 10 MHz (100 MHz in one scan) | — | MODEL_ASSUMPTION | t_RF = rf_area/Ω_RF |
| A8 | τ_m = 17.2 ns / 1 µs / 1 ms scan points | — | 17.2 ns = COMPUTATION (FeH TDA, `results_mol.json`); others MODEL_ASSUMPTION | decay rows; **real W2-state τ unknown (#6)** |
| A9 | xf = 0.007 feed fraction | — | LITERATURE (natural U abundance) | xp scaling only |
| A10 | σ_D = 0.163 GHz = 300 K U-like beam | — | MODEL_ASSUMPTION (500 nm, 377 amu) | Doppler rows |
| A11 | Decay only during RF segment | — | MODEL_ASSUMPTION (issue #3) | few-% effect at Ω/A=10, τ=17.2 ns |
| A12 | Single m→g decay manifold, Γ = 1/τ | — | MODEL_ASSUMPTION | branching unknown (BRANCHING_DATA.md) |
| A13 | No collisions/Zeeman/quadrupole in W2 code | — | MODEL_ASSUMPTION | W1 budget showed these matter |
| A14 | Ideal separation step for xp | — | MODEL_ASSUMPTION | xp is conditional, never a product assay |

UF₆ is **excluded** as a carrier: closed-shell 5f⁰, diamagnetic singlet (DIRAC tutorial;
Dau et al., J. Chem. Phys. 121, 11104 (2004)) — it cannot host the required open-shell
(J_g,J_m,I) structure.
