# W3 — cw broadband optical pumping into CPT dark states (no pulses at all)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Idea:** cw broadband drive (all 6j channels in phase) + spontaneous decay m→g with
branching |c|². When ng > nm (Jg > Jm) the ground manifold has dark states (kernel of
Cᵀ); optical pumping drives I>0 entirely into them, while I=0 (no dark state) saturates
at Pm = 0.5. Lindblad steady state.

**Model outputs** (`results_w3.json`, demonstration inputs Om/2π = 50 GHz,
Γ = 10⁻³/ns): for ng > nm (e.g. (5,4,9/2), (3,2,5/2)) the excited-state population is
**suppressed below ~1e-9** (Pm(I=0) = 0.5); for ng = nm (no dark states) S_ss = 1.
The stored `Pm_Ipos`/`S_ss` digits for dark-state rows (~1e-10, S_ss ~ 10⁹–10¹¹) sit at the
lstsq numerical floor and are **not portable across LAPACK environments** — quote only the
suppression statement, not the digits (see `SCIENCE_ASSESSMENT.md` §5, `LIMITATIONS.md`).
Every stable number above is traceable to `results_w3.json` (`W3_cpt_steady` rows) or to the
constants in `cpt_steady.py`.

## What these results show / what they do not show

**They show (within the model):** for the implemented Lindblad steady state at the
demonstration inputs, systems with ng > nm develop CPT dark states for I > 0 and the
steady-state excited population Pm(I>0) is suppressed below ~1e-9 (numerical floor; exact
digits not portable) while Pm(I=0) = 0.5; systems with ng = nm give S_ss = 1.

**They do not show:** any experimental measurement, any specific atomic species or
transition (the systems and rates are demonstration inputs — see `EVIDENCE_LEDGER.csv`),
technological readiness, or an operational separation scheme. The steady state also
presupposes a decay channel fast enough to pump (non-metastable transition) and a
separation step acting within the m-state lifetime; neither is demonstrated here.
Numerical model output is not independent physical validation.

## Files
- `cpt_steady.py` — Lindblad steady state → `results_w3.json` (import-safe: computation only under `__main__` / `main()`)
- `results_w3.json` — saved model output; validated read-only by `check_results.py`
- `results_w3.manifest.json` — provenance/environment manifest (`check_manifest.py`, schema in `MANIFEST.md`); historical fields marked `unknown`
- `EVIDENCE_LEDGER.csv` — sources/assumptions with status (verified / provisional / unknown)
- `BASELINE.md` — baseline commit + SHA-256 inventory
- `LIMITATIONS.md` — interpretation limits
- `test_w3.py` — fast tests (import safety, validator, IO contract, manifest); no model run
- `figs/fig_alt_w3_cpt.png` — S_ss per system (log scale)

## Run (from repo root)
```bash
python3 w3/cpt_steady.py        # writes w3/results_w3.json (atomic safe write)
python3 w3/check_results.py     # read-only validation, no model run
python3 w3/test_w3.py            # fast tests, no model run
```
