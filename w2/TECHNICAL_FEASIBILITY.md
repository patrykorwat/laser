# W2 — TECHNICAL FEASIBILITY STUDY

**License:** CC BY 4.0 ([../LICENSES.md](../LICENSES.md)). Baseline: `4b7b5cf`/`ea5d077`
(audited), `97b0de8` (stage-1 docs). **Export-control gate:** EU 2021/821 — no device-level
uranium-enrichment parameters are optimized here; this study assesses the *mechanism* only.

**Publication split (per the export-control gate):** the *public* methodological report covers
model structure, validation, reproducibility and uncertainty analysis. Any device-level technical
details (pulse energies, beam geometry, enrichment-cycle parameters) are kept out of this
repository and would require a formal export-control review (EU 2021/821) before any public
release. This document deliberately contains mechanism-level statements only.

## Question

Can the W2 sequence (optical π → RF on m-manifold hyperfine → optical π, same phase)
separate I=0 from I>0 isotopologues, under realistic physical constraints?

## Requirement ledger (model-derived) vs evidence

| Requirement | Threshold (model) | Evidence status |
|---|---|---|
| RF π shorter than τ_m | t_RF ≪ τ_m (10 MHz π = 50 ns fails at τ=232 ns: Pm(I=0)=0.29; needs ≳100 MHz RF or longer-lived state) | τ measured only for ⁷M₇ U I (232±25 ns, PRL 39, 1192); no long-lived U state found (#6) |
| Doppler | broadband Ω tolerates 300 K in-model (Pm(I=0) ~ (σ_D/Ω)² ~ 1.7e-5) | model-only; beam σ_D unmeasured |
| Collisions | not in W2 code; W1 budget says ≲0.1 torr | W1 model estimate |
| Polarization purity | stretched σ⁺ assumed (A2) | not demonstrated |
| Hyperfine completeness | A and B terms implemented (hq) and B values measured for 5L6/7M7 (LIT-014/017); B for other levels unmeasured (#25 stays open for full-level coverage) | Gangrsky 1997 Table 1 |
| Optical strength | dipole normalized to max; no absolute A-coefficient (#26) | missing |
| Branching/quenching | single m→g manifold (#28) | unknown |
| Separation step | ideal (xp conditional) | assumed σ_ion, unproven |
| Reproducibility | audit PASS at pinned SHA (`reproducibility/`) | done |

## Model-status caveat (issue #43)

The requirement ledger above compares against W2 code that implements the RF segment as a
**time-independent normalized transverse I_x coupling** (unit-rms normalized, not a calibrated field). Model-derived thresholds are
therefore statements about that time-independent RF-coupling model, not about a resonant RF drive.

## What is proven (levels 1–2, code+math)

- Pm(I=0)=0 exactly for any RF parameters (algebraic identity; tested to 0.0).
- Full-M unitary: Pm(I>0) = 0.74–0.95 on abstract systems at 50 GHz; broadband and
  Doppler-tolerant in-model (`results_w2_fullM.json`).
- Solver/benchmarks: 15/15 tests, 3/3 benchmarks, full-state convergence 3.9e-10, audit PASS.

## Real-system check: atomic ²³⁵U with literature parameters (`results_atomic_U235.json`, run on ATX 100.115.1.27) — A(7M7,235U)=-170.39(5) MHz and B measured (Gangrsky 1997 Table 1, #24/#30 closed); dipole still normalized to max element (#26); branching unknown (#28)

Parameters: (J_g,J_m,I)=(6,7,7/2), A_g=−60.559(3) MHz (Opt. Lett. 4, 35 — MEASUREMENT),
B_g=4104.15(20) MHz (LIT-014 MEASUREMENT), A_m=-170.39(5) MHz (LIT-015 MEASUREMENT, scanned ±~10 MHz), B_m=2630.5(5.6) MHz (LIT-017 MEASUREMENT), τ_m=232±25 ns (PRL 39, 1192 — LIT-016 MEASUREMENT), 591.5 nm line.

- **Unitary, 50 GHz:** Pm(I>0) = 0.77, **Pm(I=0) = 0 exact**, insensitive to A_m over the scan.
- **Full Lindblad, τ=232 ns, 50 GHz:** Pm(I>0)≈0.73, Pm(I=0)≈0.27–0.29 → S≈2.5–2.7, xp≈1.7–1.9%.
  The RF π at 10 MHz (50 ns) is ~20% of τ_m — this is the bottleneck; ≳100 MHz RF (t_RF≈8 ns)
  would cut Pm(I=0) to the few-% level in-model.
- Ω/A_g=10: worse (S≈0.7–1.3) — the hyperfine-resolved point is not competitive for real U.
- n_emit_optical ≈ 5e-5 at 50 GHz (negligible); at Ω/A=10 ≈ 1.2e-3, non-negative after the
  negative-Om fix (58c366e: Om = 2*pi*Om_over_A*|Ag|; the earlier negative values came from
  t_pi < 0, i.e. backward Lindblad integration, not solver noise). Emission balance
  n_emit_total = n_emit_optical + n_emit_RF is test-enforced (test_w2.py).

## What is NOT established (levels 3–4)

- A(⁷M₇,²³⁵U) = −170.39(5) MHz and B(⁷M₇,²³⁵U) = 2630.5(5.6) MHz ARE transcribed from the
  primary PDF (Gangrsky Z. Phys. D 42 (1997) Table 1; #24/#30 closed); remaining gaps:
  branching/quenching unknown (#28), dipole only normalized to max element (#26),
  B unmeasured for levels outside 5L6/7M7 (#25), no uncertainty analysis yet (roadmap stage 5).

## Verdict

**CONDITIONAL / NOT YET FEASIBLE as a technology.** The mechanism is mathematically sound
and numerically robust in-model, and broadband operation is Doppler-tolerant — but every
physical parameter that would make it real (τ_m vs t_RF, B term, branching, polarization
preparation, separation step) is either unmeasured, unmodelled, or assumed. A negative or
conditional outcome here is a valid, publishable result (ROADMAP stage 8).

## Next steps (data-first, not more solver work)

1. Close #24–#28, #30 (ledger, hyperfine B, transition data, JSON provenance, branching,
   independent literature mapping).
2. Re-run atomic-U W2 only with #30-verified parameters, via `rerun.sh <SHA>`.
3. `UNCERTAINTY_ANALYSIS.md` (stage 5), then `paper/` + Zenodo (stage 7), `FINAL_ASSESSMENT.md` (stage 8).
