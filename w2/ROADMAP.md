# W2 ROADMAP — from current state to a complete, reproducible computational study

**License:** CC BY 4.0 ([../LICENSES.md](../LICENSES.md)).
**Scope:** full computational/theoretical validation of the abstract W2 model. No laboratory
experiments required; no device-parameter optimization for uranium enrichment (export-control
gate EU 2021/821 applies before any public release of device-level details).

Goal question: **which claims about W2 are mathematically and numerically proven, which are
supported by published literature, and which remain hypotheses?**

## Levels of evidence (do not mix)

| Level | Status |
|---|---|
| 1. Code verification — does the code solve the equations? | substantially complete (`test_w2.py` 12/12, `test_compare.py` 5/5) |
| 2. Mathematical validation — consistent and stable model? | in progress (stage 1 audit open) |
| 3. Literature-based validation — parameters match published knowledge? | not completed (#6 open; #24 closed; #25 open; #26 open; #27 closed; #28 open; #29 open; #30 closed) |
| 4. Predictive validation — robust to uncertainties and alternative models? | not completed (stage 5 open) |
| 5. Experimental validation | out of scope (no lab) |

Levels 1–4 suffice for a serious theoretical publication.

## Stages

| # | Stage | Key deliverables | Status |
|---|---|---|---|
| 0 | Freeze current state | `VALIDATION_BASELINE.md`, commit tag, archived JSONs, env pins | **this commit** |
| 1 | Mathematical audit | `MATHEMATICAL_MODEL.md`, `HAMILTONIAN_AUDIT.md`, `LINDblad_AUDIT.md`, `ASSUMPTIONS.md` | open |
| 2 | Numerical validation | full-state convergence, trace/Hermiticity/PSD, analytic benchmarks, SHA-pinned reproducibility | mostly done (`test_w2.py` 12/12, `reproducibility/`) |
| 3 | Open-system scope audit | `w2/open_system_validation/` — what the Lindblad model does/doesn't represent; issue #3 | closed (#3) |
| 4 | Literature & data provenance | `EVIDENCE_LEDGER.csv`, `LITERATURE_REVIEW.md`; issue #6 | open (#6) |
| 5 | Uncertainty analysis | numerical vs model vs input-data vs epistemic uncertainty; intervals | open |
| 6 | Independent computational review | second implementation of benchmarks; written review incl. found problems | open |
| 7 | Open publication | `paper/` structure (ABSTRACT…CONCLUSIONS), CC BY 4.0 / Apache-2.0, Zenodo DOI with SHA | open |
| 8 | Final scientific assessment | `FINAL_ASSESSMENT.md` — GO / CONDITIONAL / NO-GO (all three are valid outcomes) | open |

## Immediate backlog (infrastructure first)

P0: #16 fail-fast env validation (closed), #17 NaN/Inf rejection (closed), #3 emission scope (issue closed).
P1: #18 tolerance schema, #6 literature provenance, evidence ledger, uncertainty analysis, math review.
P2: #19 audit manifest, final report, Zenodo archive.

## Guardrail

Do not keep polishing the solver forever. The goal is not a perfect program but an answer to
the four questions above. A negative result is a valid, publishable outcome.
