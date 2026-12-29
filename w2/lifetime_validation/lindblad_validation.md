# lindblad_validation — solver benchmark plan and status

## Analytic benchmark (implemented: `benchmark_lindblad.py` → `benchmark_results.json`)

Two-level system {g, e}, H = 0, single decay channel L = √Γ |g⟩⟨e|, i.e. τ = 1/Γ:

- population: P_e(t) = P_e(0)·e^(−Γt)
- coherence:  |ρ_eg(t)| = |ρ_eg(0)|·e^(−Γt/2)
- trace = 1, Hermiticity, positive semi-definiteness at all times

The benchmark integrates the Lindblad master equation with the same solver settings as
`w2/robustness_w2.py` (DOP853, rtol=1e-9) for two initial states (pure e, and 50/50
coherent superposition) and compares against the analytic solution. PASS requires
max abs deviation < 1e-6.

**Result: see `benchmark_results.json` (run on commit).**

## What is already covered in `w2/test_w2.py`

- trace/Hermiticity/PSD of the Lindblad RF segment (test `decay_segment_trace_herm_psd`)
- unitarity of the unitary sequence; Pm(I=0)=0 exact; regression vs committed JSON

## Still open

- Benchmark of the **driven** two-level (optical Bloch equations with decay) against the
  known steady state ρ_ee^ss = s/(2(1+s)) for saturation parameter s.
- Solver-convergence check (rtol 1e-9 vs 1e-11) on the full 160-dim W2 system.
- Decay during the **optical** pulses is currently neglected in `robustness_w2.py`
  (unitary U1) — needs justification (t_pi = 10 ps–1.7 ns vs τ) or inclusion.
