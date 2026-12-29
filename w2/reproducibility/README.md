# w2/reproducibility — independent reproducibility audit (issue #12)

**License:** CC BY 4.0 (docs) / Apache-2.0 (code) — [../../LICENSES.md](../../LICENSES.md).

## Contents
- `requirements.txt` — pinned Python dependencies for the w2 scripts
- `COMMIT.txt` — full commit hash these results were generated from
- `rerun.sh` — regenerates all w2 JSONs and diffs them against the committed ones
- `README.md` — this file

## Procedure (auditor)
1. `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`
2. `bash rerun.sh` → writes `rerun_results/` and a diff report
3. Any numerical diff beyond solver noise (see benchmark tolerances in
   `../lifetime_validation/benchmark_results.json`) is a finding.
4. Archive this directory + results with a DOI (Zenodo) as the defensive-publication record.
