# BRANCHING_DATA — Lindblad jump-operator audit

## Current implementation (`w2/robustness_w2.py`, decay branch)

Three jump operators, all from the single excited manifold m to the ground manifold g:

```
L_q = sqrt(Gamma) * kron(dipole(Jg,Jm,I,q).T, I_nuclear)   for q = -1, 0, +1
Gamma = 1/tau_model
```

So the model assumes **one total decay rate Γ = 1/τ_model, split over the three dipole
polarizations q with CG weights**, and **no other channels** (no decay to other electronic,
vibrational or rotational states, no quenching).

The total radiative rate must satisfy 1/τ_rad = Σ_f A_{e→f}. The current code enforces
this only for the single g-manifold "f" with a model τ.

## What a complete model requires

- Every final state f_k with its own rate Γ_k (L_k = √Γ_k |f_k⟩⟨e|), so that Γ_total = Σ Γ_k.
- Branching ratios Γ_k/Γ_total from spectroscopy (NIST ASD A-coefficients) or computation.
- Separation of radiative (τ_rad) from effective (τ_eff, incl. collisions/quenching).

## Explicitly OMITTED channel classes (issue #7) and their consequences

| Omitted class | Consequence for the model |
|---|---|
| Decay to other electronic states | real τ_rad is shorter than the single-manifold value; branching into dark states removes population silently (cf. the `eta_loss` artefact in W1) |
| Rotational/vibrational sublevels of g | emission redistributes over many final states; the effective repumping by the second optical π changes |
| Quenching / collisional deactivation (non-radiative) | τ_eff < τ_rad in any real gas; not modelled at all |
| Ionization / dissociation channels | the actual separation step; assumed, not computed (σ_ion = 1e-21 m² is an assumption) |

Until a real state is identified, the model is a **single-transition effective model**, and no
number from it may be presented as a molecular emission model.

## Status

| Item | Status |
|---|---|
| Jump operators per final state | **incomplete** — only m→g, q = −1,0,+1 |
| Total rate consistency 1/τ = ΣΓ_k | enforced only within the single-manifold approximation |
| Real branching ratios | **missing** (no identified state) |
| Emission-event counting | **done** — `robustness_w2.py` now integrates n_emit = ∫Γ·P_m dt (see `results_w2_fullM.json` → `n_emit` fields) |
