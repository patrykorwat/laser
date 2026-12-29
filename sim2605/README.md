# sim2605 — audit & re-simulation of arXiv:2605.00959

Independent verification of J. Levitt, *Separation of even-even from even-odd isotopes
using ultrafast lasers* (arXiv:2605.00959, 2026): we re-implemented the paper's
Ramsey π–τ–π† density-matrix simulation, reproduced its Table I, cross-checked against
QuTiP 5.4.0 (max diff 5.6e-17), tested the paper's quantitative claims (two do not hold:
">90% single-pass at a few torr" and the "2BR/∆int < 1e-5" arithmetic), and explored
alternative mechanisms (single 2π pulse, RF-assisted, cw CPT) that drop the essential
elements of the disclosed scheme.

**Licensing (open science / defensive publication):** documents, figures and data under
**CC BY 4.0**, code under **Apache-2.0** — see [LICENSES.md (root)](../LICENSES.md) + [LICENSES.md](LICENSES.md). No patent
filings by the authors of this repository. Export-control review required before
public release of device-level uranium-enrichment details (EU 2021/821).

## Start here

- [REPORT.md](REPORT.md) — the full audit: thesis-by-thesis verdicts, corrections, alternatives, caveats
- [MODEL_VALIDITY_AUDIT.md](MODEL_VALIDITY_AUDIT.md) — computed vs literature-confirmed vs assumed
- [RESEARCH_OVERVIEW.md](RESEARCH_OVERVIEW.md) — scope and headline findings
- [DEVICE_BUILD.md](../w1/DEVICE_BUILD.md) — engineering outline of the alternative device (+ open items, §9)
- [REPRODUCIBILITY.md](REPRODUCIBILITY.md) — exact commands and environments to rerun everything
- [REFERENCES.md](REFERENCES.md) — literature and prior art

## Layout

```
paper.pdf / paper.txt      arXiv:2605.00959 source (© author, quoted for audit)
wigner.py                  exact Wigner 6j (Racah), sympy-checked
sim.py                     the paper's model (6j couplings, H_drive/H_free, Ramsey sequence)
verify.py                  Table I, I=0 exactness, Fig 2a/2b, enrichment -> results.json
crosscheck.py              QuTiP 5.4.0 cross-check (.venv)
../w1/             W1/W2/W3 alternative mechanisms (code, results, figures)
single_pulse.py            true single 2π pulse + area-jitter MC (../w1/results_single.json)
separation_sim.py          separation-step (ionization) model (../w1/results_separation.json)
mol_pipeline.py            PySCF molecule→parameters pipeline (.venvqc, ../w1/results_mol.json)
optimize*.py, mc_sim.py, extend_scan.py   scans, noise MC, cron worker (audit); W1/W2/W3 studies live in ../w1/
figures*.py, make_drawings.py   figure/drawing generators
figs/                      all figures incl. engineering drawings (device_*.png)
results*.json              all numerical results
progress.log               cron run log
LICENSES.md + LICENSE-*     licensing policy and full license texts
```

## Quickstart

```bash
python3 verify.py        # reproduce Table I + Fig 2a/2b + enrichment audit
python3 ../w1/single_pulse.py  # alternative W1: single 2π pulse, Pm(I=0)=0 exact
.venv/bin/python crosscheck.py   # QuTiP cross-check (needs: python3 -m venv .venv && .venv/bin/pip install qutip)
```

## Status

Simulation-level results are verified in-model (machine precision); device-level claims
are hypotheses pending a real carrier molecule and measured separation cross-sections
(../w1/DEVICE_BUILD.md §9). The former 99.4% single-pass W1 number holds only in the F-only reduced model (superseded by `../w1/MODEL_VALIDITY_AUDIT.md`); it was a conditional simulation result
(σ_area ≤ 0.01 rad), not an experiment.
