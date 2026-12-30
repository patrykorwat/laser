# W2 — HAMILTONIAN_AUDIT.md

**License:** CC BY 4.0. Audits the Hamiltonian actually implemented in `robustness_w2.py`.

## Terms present

| Term | Form | Units | Status |
|---|---|---|---|
| Optical coupling | ½Ω·D, D = kron(d_q/c_ref, I_nuc) | Ω in rad/ns | present, both optical pulses |
| Hyperfine (magnetic dipole) | 2π A J·I in each electronic block | GHz | present when I>0; zero for I=0 by construction |
| RF coupling | ½Ω_RF·H_RF on m-block, unit-rms normalized | abstract | present; `rf_area` is a dimensionless control scale (THEORY.md §5a) |
| Detuning (Doppler/isotope) | −2πδ·P_m | GHz | present during all segments |
| Zeeman | NOT in W2 code | — | omitted (W1 had it; add if needed) |
| Quadrupole hyperfine | NOT in W2 code | — | omitted (checked small in W1, `results_robust.json`) |

## Consistency checks (all in `test_w2.py`, 12/12 PASS)

- Hermiticity of H (implied by construction; U unitary to 1.8e-15).
- H_RF identically zero for I=0 (dark channel).
- Same Hamiltonian in unitary and Lindblad branches during RF (fixed in `0904e7c`).
- Jump-rate closure: Σ_q L_q†L_q = Γ·P_m to 1.4e-17.

## Terms NOT modelled (scope limits)

- Rotational structure / multiple J manifolds (single (J_g,J_m) pair only).
- Other electronic states (single g and single m manifold).
- Magnetic field (Zeeman), electric field (Stark), quadrupole hyperfine.
- Collisions (dephasing Lindblad) — only spontaneous emission in the decay branch.
- Beam spatial profile, optical pumping dynamics into the stretched state.

## Known conventions that must not be misread

- GHz units with ns times (1 GHz ↔ 2π rad/ns).
- Optical pulse is π (t_pi = π/Ω): 10 ps at Ω/2π = 50 GHz; 1.67 ns at Ω/A_g = 10 (A_g = 30 MHz).
- RF pulse length t_RF = rf_area/Ω_RF: 50 ns for rf_area = π at 10 MHz; ≈67.7 ns at the
  best scanned area 4.26 (16-point discrete grid maximum, not a proven continuous optimum).
