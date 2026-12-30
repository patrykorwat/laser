# LITERATURE_REVIEW — spectroscopic evidence for W2 parameter provenance (issue #6)

**License:** CC BY 4.0. Machine-readable version: `EVIDENCE_LEDGER.csv`.

## What exists in the published record (examples, not a W2 carrier)

- **ThO H³Δ₁**: τ = 4.2 ± 0.5 ms — Ang et al., Phys. Rev. A 106, 022808 (2022),
  arXiv:2204.05904. A molecule with a ms-scale metastable state, measured. Shows that
  metastable states with τ ≫ RF-pulse lengths exist in open-shell heavy molecules.
- **Atomic U I**: NIST ASD / Corliss, J. Res. NIST 80A, 1 (1976): measured lifetimes of
  ns scale for allowed lines (e.g. 27 887 cm⁻¹ level: 7.3 ns, Klose 1975); upper limits
  for 65 levels. Atomic uranium has rich hyperfine structure (²³⁵U I = 7/2).
- **FeH**: low-lying states with ~39 ± 2 ns (Balfour et al.); our own TDA gives 17.2 ns for
  the A–X-like transition (COMPUTATION, ~10% model error, H-atom calibration off 9.5%).

## What is MISSING for W2

- No carrier molecule is identified that simultaneously has: an open-shell ground state with
  the required (J_g, J_m, I), a metastable m state with τ_m ≫ 50 ns, a strong optical g→m
  transition, and measured hyperfine constants. UF₆ is excluded (closed-shell 5f⁰).
- Therefore every τ in `results_w2_fullM.json` decay rows is a MODEL_ASSUMPTION scan
  (17.2 ns = FeH TDA computation; 1 µs = arbitrary point).

## Candidate landscape vs W2 requirements (conclusion of issue #6)

W2 needs simultaneously: open-shell (J_g, J_m, I), strong optical g→m, metastable m with
τ_m ≫ 50 ns, measured hyperfine constants.

| Candidate | Open shell + hyperfine | τ_m ≫ 50 ns | Strong optical line | Verdict |
|---|---|---|---|---|
| Atomic U I / ²³⁵U | yes (J=6, I=7/2, A=371.28 MHz ground; ⁵K₅ at 620.323 cm⁻¹, A=−68.35 MHz) | **not established** for a suitable m state | yes (many lines; isotope shift 9.21 GHz for 591 nm U III) | conditional — m-state lifetime MISSING |
| HfF⁺ | yes (eEDM ion) | yes (Q³Δ₁ τ=2.1 s) | yes | not a U carrier |
| ThO | yes | yes (H³Δ₁ τ=4.2 ms) | yes | not a U carrier |
| UF₆ | **no** (closed shell 5f⁰) | — | — | excluded |

**Formal conclusion of #6:** no reviewed candidate simultaneously satisfies all W2
requirements with published data; the W2-state τ_rad/τ_eff remains **formally unknown**.
All decay-dependent W2 numbers stay MODEL_ASSUMPTION scans. This is a valid, publishable
outcome (roadmap stage 8: CONDITIONAL at best).

## How to extend this review

For each candidate species: pull NIST ASD / HITRAN / ExoMol line lists, A-coefficients,
measured lifetimes (TCSPC / time-resolved fluorescence), hyperfine constants, and record
each in `EVIDENCE_LEDGER.csv` with evidence_type MEASUREMENT / LITERATURE / COMPUTATION /
MODEL_ASSUMPTION and its uncertainty. Never substitute a simulation-friendly value for a
missing measurement.
