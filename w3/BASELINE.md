# W3 baseline inventory (issue #34)

Baseline commit: `c753090a0ac8344d85cb5ad48cc5d6586855919f` ("rerun.sh: add
test_pipeline_integrity.py to FAST checks"). Recorded before any W3 changes from issues
#34–#42. No results were modified and the model was not run to produce this file.

## Role of each file

| File | Role | Kind |
|---|---|---|
| `cpt_steady.py` | Source code: Lindblad steady state for cw broadband drive + CPT dark states; writes `results_w3.json` when run as a program | source (generated output: `results_w3.json`) |
| `results_w3.json` | Saved model output (`W3_cpt_steady` rows) | generated data (committed artifact) |
| `figs/fig_alt_w3_cpt.png` | Figure of S_ss per system (log scale) | generated figure |
| `README.md` | Documentation of idea, verified numbers, run instructions | docs |

Dependencies of `cpt_steady.py`: `sim2605/sim.py` (`System`, `V`, `C`, `P_m`), numpy.
`sim2605/sim.py` and `sim2605/verify.py` are frozen upstream files and are never modified.

## Manifest at baseline commit (SHA-256, bytes)

| File | SHA-256 | Bytes |
|---|---|---|
| `w3/README.md` | `9e015373d065658824ff0045611cbdd3eafa1671c4860e10b4da802556fa177b` | 1036 |
| `w3/cpt_steady.py` | `ea9ccab530d49c588f94cfde83626dee846f1ad18bafc80a8be53cc7399c3918` | 2515 |
| `w3/results_w3.json` | `a81356dd477ba444f7371640817ce411e4df1cc42d25e85d8ad6889bb966202c` | 661 |
| `w3/figs/fig_alt_w3_cpt.png` | `00f963ed312aff7c8e5e83eff51277b055d00bcc0ef5dc5b86e4291e8841a02d` | 27131 |

Reproduce with: `cd w3 && sha256sum README.md cpt_steady.py results_w3.json figs/fig_alt_w3_cpt.png`

## Notes

- `results_w3.json` is a generated artifact; its provenance/environment metadata before
  this baseline is **unknown** (see `results_w3.manifest.json`, issue #37).
- Figures and results are committed artifacts; checks must treat them as read-only.
