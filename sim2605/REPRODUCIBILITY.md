# Reproducibility

**Licenses:** code Apache-2.0, docs/data CC BY 4.0 ([LICENSES.md](LICENSES.md)).

## Environment

- System python3 (3.14) with numpy, scipy, matplotlib: runs everything except `crosscheck.py` / `../alternatives/mol_pipeline.py`.
- `.venv` (qutip 5.4.0): `crosscheck.py` — QuTiP cross-check of the paper's propagators.
- `.venvqc` (python 3.12, pyscf 2.5.0, numpy 1.26.4): `../alternatives/mol_pipeline.py` — QC molecule pipeline.
  Create with: `uv venv --python 3.12 .venvqc && uv pip install --python .venvqc/bin/python pyscf==2.5.0 numpy==1.26.4 scipy==1.13.1`

## Run order

```bash
python3 wigner.py          # 6j self-test vs sympy (max err ~1e-17)
python3 verify.py          # Table I, I=0 exactness, Fig 2a/2b, enrichment -> results.json, figs/
python3 optimize.py        # pulse area / tau / grid scans        -> results_opt*.json
python3 optimize2.py / optimize3.py
python3 ../alternatives/workaround.py      # W1/W2/W3 candidates                  -> ../alternatives/results_workaround.json
python3 ../alternatives/single_pulse.py    # TRUE single 2pi pulse + area-jitter MC -> ../alternatives/results_single.json
python3 ../alternatives/separation_sim.py  # separation-step model                -> ../alternatives/results_separation.json
python3 ../alternatives/alt_study.py / ../alternatives/alt_study2.py                            -> results_alt*.json
python3 mc_sim.py          # Monte-Carlo noise (echo sequence)    -> results_mc.json, fig_mc.png
python3 figures2.py / ../alternatives/figures_workaround.py / make_drawings.py  # figures
.venv/bin/python crosscheck.py    # QuTiP 5.4.0 vs scipy: max diff 5.6e-17
.venvqc/bin/python ../alternatives/mol_pipeline.py  # FeH QC pipeline -> ../alternatives/results_mol.json
python3 extend_scan.py     # grid scan / polish (cron worker)     -> results_ext.json, progress.log
```

Expected checkpoints: Table I within 0.005 of the paper; max |qutip − scipy| ~ 1e-16;
md5 of `results.json` stable across runs (see `progress.log`).
