# W3 — cw broadband optical pumping into CPT dark states (no pulses at all)

**License:** code Apache-2.0, docs/data CC BY 4.0 — see [../LICENSES.md](../LICENSES.md). Full analysis: [../sim2605/REPORT.md](../sim2605/REPORT.md).

**Idea:** cw broadband drive (all 6j channels in phase) + spontaneous decay m→g with
branching |c|². When ng > nm (Jg > Jm) the ground manifold has dark states (kernel of
Cᵀ); optical pumping drives I>0 entirely into them, while I=0 (no dark state) saturates
at Pm = 0.5. Lindblad steady state.

**Verified numbers** (`results_w3.json`): for ng > nm (e.g. (5,4,9/2), (3,2,5/2)):
Pm(I>0) → ~1e-10, Pm(I=0) = 0.5 → **S_ss ~ 10⁹–10¹¹**; for ng = nm (no dark states)
S_ss = 1. Practical requirement: a fast-enough decay channel (non-metastable transition)
and separation within the m lifetime.

## Files
- `cpt_steady.py` — Lindblad steady state → `results_w3.json`
- `figs/fig_alt_w3_cpt.png` — S_ss per system (log scale)

## Run (from repo root)
```bash
python3 w3/cpt_steady.py
```
