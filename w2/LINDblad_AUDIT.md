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

## What would close #3

Propagate the Lindblad equation through the optical pulses as well (same L_q set), report
Pm, n_emit per segment, and compare against the current RF-only-decay results at both
operating points (50 GHz and Ω/A=10). Acceptance: documented difference + updated JSONs.
