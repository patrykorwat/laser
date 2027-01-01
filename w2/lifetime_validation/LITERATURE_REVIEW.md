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
| Atomic U I / ²³⁵U | ground ⁵L°₆ J=6, I=7/2, **A=−60.559(3) MHz** (Opt. Lett. 4, 35); ⁷M₇ 16900 cm⁻¹ **A=−170.39(5) MHz, B=2630.5(5.6) MHz** (Gangrsky Z. Phys. D 42 (1997) Table 1, transcribed from primary PDF, #30 closed); B term implemented via hq() and included for modelled levels (#25 remains open only for unmeasured levels) | **τ=232±25 ns measured** (⁷M₇, PRL 39, 1192 (1977)) | 591.5 nm line (U I; the 921(3) mK = 27.61(9) GHz isotope shift is U III — different ion, #26) | **interesting level with measured lifetime, but fit to full W2 model NOT shown** |
| HfF⁺ | yes (eEDM ion) | yes (Q³Δ₁ τ=2.1 s) | yes | not a U carrier |
| ThO | yes | yes (H³Δ₁ τ=4.2 ms) | yes | not a U carrier |
| UF₆ | **no** (closed shell 5f⁰) | — | — | excluded |

**Conclusion of #6 (corrected after review):** a real atomic-U level with a measured lifetime
exists (⁷M₇, 16 900 cm⁻¹, τ=232±25 ns, PRL 39, 1192 (1977)), and the ²³⁵U ground state has a
measured A=−60.559(3) MHz (Opt. Lett. 4, 35). **However, the first W2 run on atomic-U
parameters (commit 3ccce32) used wrong A assignments** (371.28 MHz is U-233 ⁷M₇;
−68.3457 MHz is U-235 ⁵K₅) and hand-assembled JSONs — those results are **withdrawn**
(issues #24, #27). Correct status: interesting level identified, lifetime measured, hyperfine
partially mapped; fit to the full W2 model NOT yet demonstrated. Open: #24–#30. Update: W2 was re-run on the corrected ground-state parameters
(A_g=−60.559(3) MHz, B_g=4104.15(20) MHz MEASUREMENT (LIT-014), τ=232 ns, A_m=−170.39(5) MHz MEASUREMENT (LIT-015), scanned over
range) — `../results_atomic_U235.json`, written by `atomic_u235.py` itself (#27 compliance):
unitary Pm(I>0)=0.77 with Pm(I=0)=0 exact at 50 GHz; with τ=232 ns, S≈2.5–2.7 at 10 MHz RF
(RF-length-limited).

## How to extend this review

For each candidate species: pull NIST ASD / HITRAN / ExoMol line lists, A-coefficients,
measured lifetimes (TCSPC / time-resolved fluorescence), hyperfine constants, and record
each in `EVIDENCE_LEDGER.csv` with evidence_type MEASUREMENT / LITERATURE / COMPUTATION /
MODEL_ASSUMPTION and its uncertainty. Never substitute a simulation-friendly value for a
missing measurement.
