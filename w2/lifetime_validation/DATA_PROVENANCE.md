# DATA_PROVENANCE — categories and reference sources

## Categories (every datum must carry one)

1. `MEASUREMENT` — value + uncertainty + method + conditions (e.g. time-resolved
   fluorescence / TCSPC; see PMC6816264 review of lifetime standards).
2. `LITERATURE` — citation with the exact state identification.
3. `COMPUTATION` — method, code version, basis, and a validation case (e.g. H-atom A_HF
   calibration in `w1/mol_pipeline.py`).
4. `MODEL_ASSUMPTION` — sensitivity-scan parameter; never a physical claim.

## Reference databases / tools to consult (for the W2 state, once identified)

- NIST Atomic Spectra Database — levels, transitions, A-coefficients:
  https://www.nist.gov/pml/atomic-spectra-database
- NIST Atomic Spectra Bibliographic Database — lifetime measurements:
  https://www.nist.gov/pml/nist-atomic-spectra-bibliographic-databases
- GSI qspec — multi-channel Lindblad spectroscopy modelling:
  https://repository.gsi.de/record/362253/
- For molecules: HITRAN / ExoMol (rovibronic line lists), Franck–Condon factors for
  branching, and measured lifetimes from the primary literature of the specific species.

## Rule

A number like "17 ns" is not evidence. Evidence = exact state identification + method +
value + uncertainty + conditions. Until that exists for the W2 excited state, all lifetime
rows in `results_w2_fullM.json` are `MODEL_ASSUMPTION` scans.
