# W2 — MATHEMATICAL_MODEL.md (stage 1: mathematical audit)

**License:** CC BY 4.0. Baseline commits: `9c741d5`, `e8dcd2c`, `4b7b5cf`.

## 1. Hilbert space

Abstract atom/molecule: electronic ground manifold g with angular momentum J_g and
excited manifold m with J_m; nuclear spin I. Basis (uncoupled, as implemented in
`robustness_w2.py`):

```
|g, M, m_I>  M = -J_g..J_g,  m_I = -I..I        (n_g = (2J_g+1)(2I+1) states)
|m, M', m_I'> M' = -J_m..J_m                     (n_m = (2J_m+1)(2I+1) states)
```

Total dimension N = n_g + n_m (160 for (J_g,J_m,I) = (4,5,7/2)). Initial state:
stretched electronic state M = +J_g with unpolarized nuclear spin (see ASSUMPTIONS.md).

## 2. Operators

- Electronic dipole (q = ±1, 0): `d_q` from Clebsch–Gordan, normalized by the stretched
  coupling c_ref = max|d_{+1}| (so the stretched channel has unit coupling).
- Hyperfine: H_hfs = 2π[A_g J_g·I ⊕ 0_m ; 0_g ⊕ A_m J_m·I] (GHz units; 1 GHz = 2π rad/ns).
- RF: H_RF = unit-rms-normalized I_x projected on the m-block. **For I = 0, H_RF ≡ 0.**
- Detuning: δ shifts the m-block: H -= 2πδ P_m.

## 3. Sequence (W2)

```
U1  = exp(-i (½ Ω D + H_hfs) t_pi),  t_pi = π/Ω
U_RF= exp(-i (½ Ω_RF H_RF + H_hfs) t_RF), t_RF = rf_area/Ω_RF      [decay added in Lindblad runs]
U   = U1 · U_RF · U1          (second optical π, SAME phase)
```

## 4. Observables

| Symbol | Definition | Class |
|---|---|---|
| Pm | Tr(P_m ρ_final) | model observable |
| S | Pm(I>0)/Pm(I=0) | model ratio (undefined at Pm(I=0)=0) |
| xp | S·xf/((S−1)xf+1), xf=0.007 | conditional in-model number, NOT a measurement |
| n_emit_expected_RF | ∫ Γ Tr(P_m ρ) dt over the RF segment | ensemble expectation, RF segment only |
| loss | 1 − Tr(ρ) | numerical diagnostic only |

## 5. Exact algebraic anchor

For I = 0: H_RF = 0 ⇒ U_RF = 1, and for the stretched two-level channel U1² = −1, hence
**Pm(I=0) = 0 exactly** for any RF area — verified numerically to 0.0 in `test_w2.py`
(both F-only and full-M). This identity is independent of all model parameters.

## 6. Verification status of this document

- Operators and sequence cross-checked against `w1/full_M_model.py` (6j symbols sympy-checked
  in `sim2605/wigner.py`).
- Unitarity of the sequence: max|U†U−I| = 1.8e-15 (`results_test_w2.json`).
- Independent review of these equations by a second reader: **open** (roadmap stage 6).
