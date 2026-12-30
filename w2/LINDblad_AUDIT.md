# W2 — LINDblad_AUDIT.md (open-system scope; relates to issue #3)

**License:** CC BY 4.0.

## Master equation as implemented (RF segment only, `robustness_w2.py`)

```
dρ/dt = -i[H, ρ] - ½{ΓP_m, ρ} + Σ_q L_q ρ L_q†
L_q = √Γ · kron(d_q^T, I_nuc) restricted to m→g,  q = -1, 0, +1
Γ = 1/τ_model
```

## Verified properties

- Closure: Σ_q L_q† L_q = Γ P_m (test: 1.4e-17).
- Trace preservation, Hermiticity, PSD of the decay segment (test: 2.6e-16 / 2.3e-16 / −2e-9).
- Solver vs analytic two-level benchmark: dev < 5e-10; driven Bloch steady state dev 4e-8
  (`lifetime_validation/benchmark_results.json`, all PASS).
- Full-state convergence 160-dim: max|Δρ| = 3.9e-10, |Δn_emit| = 3.3e-16 (rtol 1e-9 vs 1e-11).

## Scope limits (issue #3 — OPEN)

1. **Decay acts ONLY during the RF segment.** The two optical π pulses are unitary.
   Neglect quantified (upper bound Γ·t_pi; ideal π pulse gives Γ·t_pi/2):
   ≈ 5.8e-4 per pulse at Ω/2π = 50 GHz (t_pi = 10 ps), ≈ 0.049 at Ω/A_g = 10 (t_pi = 1.67 ns)
   for τ = 17.2 ns. At the hyperfine-resolved point this is a few-% effect — not negligible.
2. Single decay manifold pair (m→g only); no other electronic/rovibrational channels,
   no quenching (see `lifetime_validation/BRANCHING_DATA.md`).
3. Markov approximation assumed (memoryless bath); no spectral density of the radiation
   field is modelled — valid only if the transition linewidth is much smaller than relevant
   dynamics, which holds here (Γ ~ MHz–GHz vs dynamics ~ GHz) but is a model assumption.
4. `n_emit_expected_RF` is the ENSEMBLE expectation over the RF segment, not a per-trajectory
   photon count.

## Issue #3 — RESOLVED (this commit)

`run_full_lindblad()` propagates the same Lindblad equation through ALL THREE segments
(optical π, RF, optical π). Comparison vs RF-only decay, in `results_w2_fullM.json` →
`decay_all_segments`:

| Operating point | τ | full-Lindblad Pm(I>0) / Pm(I=0) | RF-only Pm(I>0) / Pm(I=0) | n_emit_optical |
|---|---|---|---|---|
| Ω/2π = 50 GHz | 17.2 ns | 0.8176 / 0.980 | 0.8178 / 0.980 | 5e-4 |
| Ω/2π = 50 GHz | 1 µs | 0.7823 / 6.6e-2 | 0.7823 / 6.6e-2 | ~0 |
| Ω/A_g = 10 | 17.2 ns | **0.7081 / 0.939** | 0.7367 / 0.972 | **0.077** |
| Ω/A_g = 10 | 1 µs | 0.7967 / 6.1e-2 | 0.7978 / 5.9e-2 | 0.0022 |

Conclusion: at the broadband point the neglected optical-pulse emission is ~5e-4 (matches the
Γ·t_pi upper bound, ≈ half for an ideal π pulse) — negligible. At Ω/A_g = 10 with τ = 17.2 ns
it is **~8% of the excited population (n_emit_optical = 0.077)**, shifting Pm(I>0) by ~4% —
there the full-Lindblad numbers are the correct ones. At τ = 1 µs the effect is ≤2% everywhere.
