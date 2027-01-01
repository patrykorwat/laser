# laser

Personal collection of experiments, notes and tools. 
Other directories are assorted older experiments and documents; see each folder for details.

- [`sim2605/`](sim2605/README.md) — audit & re-simulation of arXiv:2605.00959 (active)
- [`w1/`](w1/README.md) — single broadband 2π pulse; includes [DEVICE_BUILD.md](w1/DEVICE_BUILD.md) (engineering outline + drawings)
- [`w2/`](w2/README.md) — RF-assisted π–RF–π (RF only addresses I>0)
- [`w3/`](w3/README.md) — cw broadband CPT pumping into dark states

Each variant folder has its own README, code, results and figures and imports the model from `sim2605/`.

## Status of variants (do not mix classes)

- **Abstract model (current):** `w2/` — π–RF–π on an abstract (J_g,J_m,I) system; results are model claims, reproducible via `w2/reproducibility/rerun.sh <SHA>`.
- **Historical results:** `w1/` full-M chain and `w2/rf_assisted.py` F-only results — kept, labeled HISTORICAL in `w2/VALIDATION_BASELINE.md`; not current predictions.
- **Real-system candidates under review:** atomic ²³⁵U (⁷M₇, 16900 cm⁻¹, τ=232±25 ns) — parameters partially unverified; issues #24 closed #25 open #26 open #27 closed #28 open #29 closed #30 closed; `w2/results_atomic_U235.json` (619c3c2, on ATX) uses measured A/B/τ (Gangrsky 1997 Table 1, Ramanujam 1977; #24/#30 closed) — a literature-parameter model scan, still not a validated device result (dipole normalized #26, branching unknown #28).
- **Withdrawn results:** the `3ccce32` atomic-U JSONs (wrong isotope/level assignments) were removed in `a390518`; see `w2/lifetime_validation/ATOMIC_U235_PROVENANCE_AUDIT.md`.
- **Unconfirmed properties:** any real-carrier lifetime, branching ratios, absolute dipole moments — see `w2/lifetime_validation/EVIDENCE_LEDGER.csv` (MISS-*/TBD rows).

## License

Docs/data/figures **CC BY 4.0**, code **Apache-2.0** — see [LICENSES.md](LICENSES.md) for the policy and full license texts.
