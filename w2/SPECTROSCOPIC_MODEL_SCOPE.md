# SPECTROSCOPIC_MODEL_SCOPE.md — what the model does and does not represent (issue #25/#26)

**License:** CC BY 4.0.

## What the full-M model represents

- Complete magnetic sublevel basis |J,M⟩⊗|I,m_I⟩ for ONE (J_g,J_m) pair — "full M".
- Magnetic-dipole hyperfine: H_hfs = 2π A J·I in each electronic block (`w1/full_M_model.py:hfs`).
- Optical dipole D normalized to its largest element (stretched channel = 1).
- Optional RF on I_x within m; optional detuning; optional Lindblad decay m→g (3 polarizations).

## What it does NOT represent

- **Electric-quadrupole hyperfine B term** — nonzero for U-235 levels (Gerstenkorn–Luc;
  Gangrsky Z. Phys. D 42 (1997)) but `hfs()` alone has only the A term; the code adds `hq()` when `Bg`/`Bm` are provided
  (`robustness_w2.py`, `atomic_u235.py`), so B IS implemented for the modelled levels and measured
  for 5L6/7M7. "Full hyperfine structure of a real atom" is still NOT claimed — levels without
  measured B remain uncovered (#25).
- Rotational/vibrational structure (atoms: none; molecules: ignored).
- Absolute optical transition strength: D is normalized to max element; the 591.5 nm line
  wavelength is metadata, not a Hamiltonian input; no A-coefficient/Einstein coefficient is
  used (#26).
- Other electronic states, branching, quenching, collisions, Zeeman, Stark.
- Ionization/dissociation separation step (assumed ideal in xp).

## U I vs U III

Neutral-atom (U I) and doubly-ionized (U III) data are different electronic systems and must
not be mixed (#26). The 921(3) mK = 27.61(9) GHz isotope shift in the ledger is U III 591.313 nm (mK = millikayser = 10⁻³ cm⁻¹); U I values
come from NIST U I tables / PRL 39, 1192 / Opt. Lett. 4, 35 / Z. Phys. D 42.
