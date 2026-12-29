# Research overview — audit of arXiv:2605.00959 and broadband-laser isotope-separation mechanisms

**License:** CC BY 4.0 (see [LICENSES.md (root)](../LICENSES.md) + [LICENSES.md](LICENSES.md)).

## Goal

Independent, reproducible verification of the simulation behind arXiv:2605.00959
(Levitt, *Separation of even-even from even-odd isotopes using ultrafast lasers*, 2026),
identification of incorrect or overstated claims, and exploration of alternative
mechanisms that differ in essential elements from the disclosed scheme.

## What is here

| File | Role |
|---|---|
| [REPORT.md](REPORT.md) | the full audit: thesis-by-thesis verification, corrections, alternatives, caveats |
| [DEVICE_BUILD.md](../w1/DEVICE_BUILD.md) | engineering outline of the alternative (single-2π-pulse) device — see its §9 for open items |
| `verify.py`, `sim.py`, `wigner.py` | reproduction of the paper's model (scipy; QuTiP cross-check in `crosscheck.py`) |
| `alt_study*.py`, `../w1/single_pulse.py`, `../w1/separation_sim.py`, `../w1/mol_pipeline.py` | alternative mechanisms W1/W2/W3, noise MC, separation-step and QC molecule pipeline |
| `results*.json`, `figs/*.png`, `progress.log` | data, figures, run log |
| [REPRODUCIBILITY.md](REPRODUCIBILITY.md) | how to rerun everything |
| [REFERENCES.md](REFERENCES.md) | literature and prior art |

## Headline findings (details and caveats in REPORT.md)

- Table I of the paper reproduced to ≤0.005 with the rms-coupling normalization; Pm(I=0)=0 exactly; QuTiP cross-check max diff 5.6e-17.
- Two claims of the paper do not hold: ">90% single-pass at a few torr" (needs P·τ ≤ 0.05 torr·ns) and "2BR/∆int < 1e-5" (actually 2e-4).
- Alternative single-2π-pulse mechanism (W1): Pm(I=0)=0 exact, no dark interval. F-only reduced model gave Pm(I>0)=0.43–0.65 and xp = 99.36% (σ_area ≤ 0.01 rad), but the **full M-resolved model shows no selectivity for ps pulses and xp ≲ 3% (τ_rad = 17 ns) / ≲ 59% (τ = 1 µs) for ns pulses** (`../w1/MODEL_VALIDITY_AUDIT.md`) — **simulation results, not experiments**.

## Publication policy

Open science / defensive publication: all results public, documents & data under CC BY 4.0, code under Apache-2.0, archived releases with DOI (Zenodo) — see [LICENSES.md (root)](../LICENSES.md) + [LICENSES.md](LICENSES.md). No patent filings by the authors of this repository.

**Export-control gate:** public release of device-level uranium-enrichment details requires prior export-control review (EU 2021/821 and national law); see LICENSES.md.
