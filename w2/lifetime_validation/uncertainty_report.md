# uncertainty_report — structure (to be filled when real data arrive)

## Budget structure

| Quantity | Value | Uncertainty | Source/tag | Propagated to |
|---|---|---|---|---|
| τ_rad (W2 excited state) | TBD | TBD | TBD (MEASUREMENT/LITERATURE/COMPUTATION) | Pm(I=0) decay rows, S, xp |
| A_g, A_m (hyperfine constants) | TBD | TBD | TBD | all hyperfine-resolved rows |
| Ω (Rabi frequency) | model input | area jitter σ=0.01 rad | MODEL_ASSUMPTION | Pm(I=0) residual |
| σ_D (Doppler width) | model input | — | MODEL_ASSUMPTION (300 K ↔ beam) | Doppler rows |
| RF coupling (physical calibration) | TBD | TBD | MISSING | rf_area ↔ real pulse |

## Rule

Every row in `results_w2_fullM.json` must be traceable to tagged inputs only. When a real
state is identified, this table is filled first and the simulation is re-run with the
measured values **plus uncertainties**, not with point values chosen for a good outcome.
