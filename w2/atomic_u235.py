"""Atomic 235U W2 evaluation — multiprocessing, parameters from EVIDENCE_LEDGER.

Verified: A(5L6 ground, 235U) = -60.559(3) MHz (Opt. Lett. 4, 35; LIT-013);
B(5L6, 235U) = 4104.15(20) MHz (LIT-014, MEASUREMENT, Childs 1979 / Gangrsky 1997 Table 1);
tau(7M7, 16900 cm-1) = 232(25) ns (Ramanujam PRL 39 1192; LIT-016);
A(7M7, 235U) = -170.39(5) MHz, B(7M7, 235U) = 2630.5(5.6) MHz (LIT-015/LIT-017, MEASUREMENT, transcribed from Gangrsky Z. Phys. D 42 (1997) Table 1 p.2, DOI 10.1007/s004600050325; cross-checked: 371.28(13)/-170.39(5) = -2.1785 vs published ratio -2.1790(10)).
Output written BY THIS SCRIPT ONLY: results_atomic_U235.json (issue #27 compliance).
"""
import os, sys, json
import numpy as np
from multiprocessing import get_context
try:
    Pool = get_context("fork").Pool   # forkserver is unreliable in some containers
except ValueError:
    Pool = get_context().Pool          # portable fallback (e.g. Windows)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w1"))
sys.path.insert(0, HERE)
os.chdir(HERE)
import robustness_w2 as rw
import contract
from pipeline_utils import safe_dump_json

AgU = -0.060559                    # GHz, LIT-013 MEASUREMENT
BgU = 4.10415                      # GHz, LIT-014 MEASUREMENT (B 5L6 235U = 4104.15(20) MHz)
BmU = 2.6305                       # GHz, LIT-017 MEASUREMENT (B 7M7 235U = 2630.5(5.6) MHz)
TAU = 232.0                        # ns, LIT-016 MEASUREMENT
AmU_SCAN = [-0.18, -0.17039, -0.16]   # GHz; -0.17039 = LIT-015 MEASUREMENT A(7M7,235U)=-170.39(5) MHz (center)
XF = rw.XF

# #49: provenance of the optical line used in this script (pinned per NIST Handbook
# "Persistent Lines of Neutral Uranium (U I)"): wavelength_air 5915.385 A = 591.5385 nm,
# lower 5L6 J=6 (ground, 0 cm-1) -> upper 7M7 J=7 (16900.386 cm-1).
# Vacuum wavelength from the level energy: 1e7/16900.386 = 591.7025 nm (4 places).
# Cross-check: air value x n_air (~1.0002765) = 591.7020 nm; residual ~0.0005 nm
# (~0.4 GHz) vs the energy route = rounding of the NIST air wavelength vs level energy.
# The air-vs-vac difference (~0.164 nm ~ 140 GHz) is NOT a physical detuning (photon
# frequency is invariant air<->vac) — it is the systematic-error RISK when mixing
# air and vacuum conventions in one pipeline.
# The NIST Aki (0.045e8 s-1, refs PKE80/M00) is a COMPILATION value — candidate only,
# NOT in EVIDENCE_LEDGER while #56 is open (quarantine); single-line Aki vs sum over
# 7M7 channels is unresolved (#56).
LINE_PROVENANCE = {
    "line_nm": 591.5385,
    "line_convention": "air",
    "line_vacuum_nm": 591.7025,                 # = 1e7/16900.386 cm-1, 4 places
    "line_vacuum_from_energy_note": "1e7/16900.386 = 591.7025 nm; air x n_air ~ 591.7020 nm; residual ~0.0005 nm ~ 0.4 GHz = rounding of NIST air value vs level energy",
    "air_vacuum_shift_note": "air->vac ~0.164 nm ~ 140 GHz at 591.5 nm — systematic-error risk when mixing conventions, NOT a physical detuning (photon frequency invariant)",
    "lower_level": "5L6 J=6, 0 cm-1 (ground)",
    "upper_level": "7M7 J=7, 16900.386 cm-1",
    "line_wavelength_source": "NIST Handbook 'Persistent Lines of Neutral Uranium (U I)', wavelength_air = 5915.385 A (column: air wavelength, Angstrom)",
    "aki_value_compilation": "0.045e8 s-1 (NIST persistent-lines table, units 1e8 s-1)",
    "aki_ref_pke80": "Palmer, Keller, Engleman Jr., LA-8251-MS (1980)",
    "aki_ref_m00": "Morton, ApJS 130, 403 (2000) — compilation",
    "line_source": "NIST Handbook Persistent Lines of U I (compilation; primary-source Aki pending #56)",
    "line_note": "dipole normalized to max element (#26); single-line Aki vs sum over 7M7 channels unresolved (#56)",
}

def unitary_point(args):
    I, omtag, ra, am = args
    kw = dict(Om_GHz=50.0) if omtag == "Om50GHz" else dict(Om_over_A=10.0)
    w = rw.W2(6, 7, I, Ag=AgU, Am=am, Bg=BgU, Bm=BmU, **kw)
    p, _, _ = w.run(float(ra))
    return p

def decay_point(args):
    I, omtag, ra, am = args
    kw = dict(Om_GHz=50.0) if omtag == "Om50GHz" else dict(Om_over_A=10.0)
    w = rw.W2(6, 7, I, Ag=AgU, Am=am, Bg=BgU, Bm=BmU, **kw)
    return rw.run_full_lindblad(w, float(ra), TAU)

def build_params():
    """Export-torus params dict (testable without running the simulation) — #51/#53:
    b_state fields + tau as a contract object {value, uncertainty, status}."""
    return {"Jg": 6, "Jm": 7, "I": 3.5, "Ag_GHz": AgU, "Ag_source": "LIT-013 Opt.Lett.4,35 MEASUREMENT",
            "Bg_GHz": BgU, "Bg_source": "LIT-014 MEASUREMENT 4104.15(20) MHz", "Bm_GHz": BmU, "Bm_source": "LIT-017 MEASUREMENT 2630.5(5.6) MHz",
            "Am_GHz_scan": AmU_SCAN, "Am_source": "LIT-015 MEASUREMENT -170.39(5) MHz (Gangrsky 1997 Table 1)",
            "tau_ns": TAU, "tau_source": "LIT-016 PRL 39 1192 MEASUREMENT",
            "tau": {"value": TAU * 1e-9, "uncertainty": 25e-9, "status": "measured"},
            "b_state_ground": rw.b_state_of(BgU), "b_state_excited": rw.b_state_of(BmU),
            **LINE_PROVENANCE,
            **contract.model_assumption_flags()}


if __name__ == "__main__":
    R = {"params": build_params(),
         "note": "results written by this script only; reproducible via reproducibility/rerun.sh <SHA>"}
    ras = list(np.linspace(0.2, 2 * np.pi, 16))
    nproc = min(8, os.cpu_count() or 4)
    # phase 1: all unitary scans (parallel per config), remember best rf area
    best_ra = {}
    for omtag in ["Om50GHz", "OmA10"]:
        for am in AmU_SCAN:
            jobs = [(3.5, omtag, ra, am) for ra in ras]
            with Pool(nproc) as pool:
                ps = pool.map(unitary_point, jobs)
            best = int(np.argmax(ps))
            best_ra[(omtag, am)] = ras[best]
            p0 = unitary_point((0, omtag, ras[best], am))
            key = f"unitary_{omtag}_Am{am}"
            R[key] = {"best_Pm": round(float(ps[best]), 5), "best_rf_area": round(float(ras[best]), 3),
                      "Pm_I0": p0, "rows": [round(float(p), 5) for p in ps]}
    # phase 2: ALL decay runs (full Lindblad, I>0 and I=0) in ONE pool -> ~6x faster than serial
    # decay args in fixed order: [I>0 for all (omtag,am)] then [I=0 for all (omtag,am)]
    decay_args = [(3.5, omtag, best_ra[(omtag, am)], am) for omtag in ["Om50GHz", "OmA10"] for am in AmU_SCAN] + \
                 [(0, omtag, best_ra[(omtag, am)], am) for omtag in ["Om50GHz", "OmA10"] for am in AmU_SCAN]
    with Pool(nproc) as pool:
        decay_res = pool.map(decay_point, decay_args)
    half = len(decay_res) // 2
    for i, omtag in enumerate(["Om50GHz", "OmA10"]):
        for j, am in enumerate(AmU_SCAN):
            f1 = decay_res[i * len(AmU_SCAN) + j]
            f0 = decay_res[half + i * len(AmU_SCAN) + j]
            S = f1["Pm"] / f0["Pm"] if f0["Pm"] > 0 else None
            xp = S * XF / ((S - 1) * XF + 1) if S else None
            R[f"decay_tau232_{omtag}_Am{am}"] = {
                "rf_area": round(float(best_ra[(omtag, am)]), 3), "Pm_Igt0": round(f1["Pm"], 6),
                "Pm_I0": round(f0["Pm"], 8), "n_emit_total": round(f1["n_emit_total"], 6),
                "n_emit_optical": round(f1["n_emit_optical"], 6), "n_emit_RF": round(f1["n_emit_RF"], 6),
                "S": S and round(S, 2), "xp": xp and round(xp, 5),
                "solver_nfev": f1["solver_nfev"], "solver_steps": f1["solver_steps"]}
            print(f"[U235] {omtag} Am={am}: decay Pm(I>0)={f1['Pm']:.4f} Pm(I=0)={f0['Pm']:.2e} S={S and round(S,1)}", flush=True)
    safe_dump_json("results_atomic_U235.json", R, indent=1, default=float)
    print("saved results_atomic_U235.json", flush=True)
