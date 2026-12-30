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
| Atomic U I / ²³⁵U | yes: ⁵L°₆ J=6, I=7/2, **A=371.28 MHz**; ⁷M₇ 16900.386 cm⁻¹ **A=−68.3457(10) MHz** (Z. Physik D; PRL 39, 1192) | **τ=232±25 ns measured** (⁷M₇, PRL 39, 1192 (1977)) — 591.5 nm line | yes (591.5 nm; isotope shift 9.21 GHz U III 591.313 nm) | **REAL CANDIDATE — evaluated in `results_atomic_U235.json`** |
| HfF⁺ | yes (eEDM ion) | yes (Q³Δ₁ τ=2.1 s) | yes | not a U carrier |
| ThO | yes | yes (H³Δ₁ τ=4.2 ms) | yes | not a U carrier |
| UF₆ | **no** (closed shell 5f⁰) | — | — | excluded |

**Conclusion of #6 (updated after deeper search):** atomic ²³⁵U is a REAL candidate with
all model parameters measured in the literature — (J_g,J_m,I)=(6,7,7/2), A_g=371.28 MHz,
A_m=−68.3457(10) MHz, τ_m=232±25 ns, 591.5 nm line. W2 was run on these parameters
(`../results_atomic_U235.json`, computed on the 20-core ATX host spark-27b7):

- unitary, 50 GHz: Pm(I>0)=0.775, **Pm(I=0)=0 exact**;
- full Lindblad, τ=232 ns: needs RF π ≪ 232 ns — at 10 MHz (50 ns) Pm(I=0)=0.29 (S=2.5,
  xp=1.7%); at Ω/A=10 S=0.84. So the binding constraint on real ²³⁵U is the RF pulse length
  vs 232 ns (≳100 MHz RF would give t_RF≈8 ns → few-% Pm(I=0)), or a longer-lived state.

The W2-state parameters are therefore **no longer UNKNOWN**: they are literature values
for atomic ²³⁵U, with the residual open item being a longer-lived uranium state (not found
in reviewed sources) and branching ratios.

## How to extend this review

For each candidate species: pull NIST ASD / HITRAN / ExoMol line lists, A-coefficients,
measured lifetimes (TCSPC / time-resolved fluorescence), hyperfine constants, and record
each in `EVIDENCE_LEDGER.csv` with evidence_type MEASUREMENT / LITERATURE / COMPUTATION /
MODEL_ASSUMPTION and its uncertainty. Never substitute a simulation-friendly value for a
missing measurement.
