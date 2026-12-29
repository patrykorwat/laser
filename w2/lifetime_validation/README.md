# W2-LIFETIME-VALIDATION — project card

**License:** docs/data CC BY 4.0, code Apache-2.0 ([../../LICENSES.md](../../LICENSES.md)).
**Scope:** general spectroscopic and mathematical validation of the excited-state lifetime
assumptions and of the Lindblad decay model used in `w2/robustness_w2.py`. This is **not**
a device or enrichment-parameter study — no carrier-material selection, no operating-point
optimization for uranium separation. Export-control gate (EU 2021/821) applies before any
public release of device-level details.

## Goal

Establish whether the excited state required by W2 has an independently confirmed real
lifetime, and whether the Lindblad decay implementation correctly describes its evolution.

## Three quantities that must not be mixed

| Quantity | Meaning | Current status in W2 |
|---|---|---|
| τ_rad | radiative lifetime = 1/Σ_f A_{e→f} (NIST definition) | **unknown** — no identified state |
| τ_eff | effective lifetime in a real environment (incl. quenching) | **unknown** |
| τ_model | value assumed in the simulation | 17.2 ns (FeH TDA value, model assumption) and 1 µs (arbitrary sensitivity point) — see `LIFETIME_EVIDENCE.md` |

## Completion criteria (currently 1/7 — only the solver benchmark is done)

- [ ] Exact physical state identified in literature/independent data
- [ ] Lifetime sources and uncertainties collected
- [ ] Radiative branching channels identified
- [ ] τ_rad vs τ_eff separated
- [x] Lindblad solver passed independent analytic tests (`benchmark_lindblad.py` → `benchmark_results.json`)
- [ ] All channels within the documented model accounted for
- [ ] Results reproducible; assumptions separated from data

## Files

- `LIFETIME_EVIDENCE.md` — provenance table for every τ value used anywhere in the repo
- `BRANCHING_DATA.md` — current Lindblad jump operators and what a complete set requires
- `DATA_PROVENANCE.md` — data categories and reference databases (NIST ASD, NIST bibliographic DB, qspec)
- `lindblad_validation.md` — benchmark plan and status
- `benchmark_lindblad.py` → `benchmark_results.json` — analytic two-level benchmark (PASS/FAIL)
- `uncertainty_report.md` — uncertainty budget structure (to be filled when real data arrive)
