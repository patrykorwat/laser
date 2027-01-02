"""Isotope selectivity of the W2 sequence for atomic U: 233U vs 235U.

Uses measured hyperfine constants from Gangrsky Z. Phys. D 42 (1997) Table 1 (primary PDF):
  5L6 ground: A(235U) = -60.559(3) MHz, B(235U) = 4104.15(20) MHz  (LIT-013/014)
              A(233U) = 131.33(10) MHz, B(233U) = 3074.3(4.8) MHz (LIT-019)
  7M7 16900 cm-1: A(235U) = -170.39(5) MHz, B(235U) = 2630.5(5.6) MHz (LIT-015/017)
                   A(233U) = +371.28(13) MHz, B(233U) = 1980.1(6.1) MHz (LIT-018)
  tau(7M7) = 232(25) ns (LIT-016, isotope-agnostic total lifetime measurement)
Same optical/RF sequence for both isotopes; dipole normalized to max element (#26).
Output written BY THIS SCRIPT ONLY: results_isotope_selectivity.json
"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))          # for pipeline_utils
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w1"))
os.chdir(HERE)
import robustness_w2 as rw
import contract
from pipeline_utils import safe_dump_json, aggregate_scan, selectivity_rf_area
from multiprocessing import get_context
try:
    Pool = get_context("fork").Pool
except ValueError:
    Pool = get_context().Pool

XF = rw.XF
TAU = 232.0
ISOTOPES = {
    "U235": dict(Ag=-0.060559, Bg=4.10415, Am=-0.17039, Bm=2.6305),   # LIT-013/014/015/017
    "U233": dict(Ag=0.13133, Bg=3.0743, Am=0.37128, Bm=1.9801),       # LIT-019/018 (Gangrsky Table 1)
}
OMTAGS = ["Om50GHz", "OmA10"]

def unitary_point(args):
    iso, omtag, ra = args
    kw = dict(Om_GHz=50.0) if omtag == "Om50GHz" else dict(Om_over_A=10.0)
    p = ISOTOPES[iso]
    w = rw.W2(6, 7, 3.5, Ag=p["Ag"], Am=p["Am"], Bg=p["Bg"], Bm=p["Bm"], **kw)
    return w.run(float(ra))[0]

def decay_point(args):
    iso, omtag, ra = args
    kw = dict(Om_GHz=50.0) if omtag == "Om50GHz" else dict(Om_over_A=10.0)
    p = ISOTOPES[iso]
    w = rw.W2(6, 7, 3.5, Ag=p["Ag"], Am=p["Am"], Bg=p["Bg"], Bm=p["Bm"], **kw)
    t_start = time.time()
    def prog(seg, nfev, steps):
        print(f"    [{iso} {omtag} rf={ra:.2f}] segment {seg}/3 done: nfev={nfev} steps={steps} "
              f"({time.time()-t_start:.0f}s)", flush=True)
    return rw.run_full_lindblad(w, float(ra), TAU, progress=prog)

def build_params():
    """Export-torus params dict (testable without running the simulation) — #51."""
    bstates = {}
    for iso, pp in ISOTOPES.items():
        bstates[f"{iso}_b_state_ground"] = rw.b_state_of(pp.get("Bg"))
        bstates[f"{iso}_b_state_excited"] = rw.b_state_of(pp.get("Bm"))
    return {**{f"{iso}_{k}": v for iso, pp in ISOTOPES.items() for k, v in pp.items()},
            **bstates,
            "tau_ns": TAU, "sources": "Gangrsky Z. Phys. D 42 (1997) Table 1 (LIT-013..018); Ramanujam PRL 39 1192 (LIT-016)",
            **contract.model_assumption_flags()}


if __name__ == "__main__":
    R = {"params": build_params(),
         "note": "written by this script only; reproducible via reproducibility/rerun.sh <SHA>"}
    ras = list(np.linspace(0.2, 2 * np.pi, 16))
    nproc = min(2, os.cpu_count() or 4)   # Pool(2): ~2GB/worker; more workers thrash the 14GB host (shared with other tenants)
    t0 = time.time()
    def log(msg):
        print(f"[{(time.time()-t0)/60:6.1f} min] {msg}", flush=True)
    # per-variant optima are stored in best_by_omtag — a shared `best` variable would let
    # the last omtag overwrite earlier ones (regression-tested in test_pipeline_integrity.py)
    best_by_omtag = {}
    for omtag in OMTAGS:
        jobs = [(iso, omtag, ra) for iso in ISOTOPES for ra in ras]
        ps = []
        with Pool(nproc) as pool:
            for k, p in enumerate(pool.imap(unitary_point, jobs), 1):
                ps.append(p)
                if k % 4 == 0 or k == len(jobs):
                    log(f"unitary {omtag}: {k}/{len(jobs)} done")
        best_by_omtag.update(aggregate_scan(jobs, ps))
        best = best_by_omtag[omtag]
        for iso in ISOTOPES:
            R[f"unitary_{omtag}_{iso}"] = {"best_Pm": round(float(best[iso][0]), 5),
                                           "best_rf_area": round(float(best[iso][1]), 3)}
        log(f"unitary {omtag}: best " + ", ".join(f"{iso}: Pm={best[iso][0]:.4f} @rf={best[iso][1]:.2f}" for iso in ISOTOPES))
        djobs = [(iso, omtag, best[iso][1]) for iso in ISOTOPES]
        with Pool(nproc) as pool:
            ds = []
            for k, d in enumerate(pool.imap(decay_point, djobs), 1):
                ds.append(d)
                log(f"decay {omtag}: {k}/{len(djobs)} done")
        for iso, d in zip(ISOTOPES, ds):
            log(f"decay {omtag} {iso}: Pm={d['Pm']:.4f} nfev={d['solver_nfev']} steps={d['solver_steps']}")
            R[f"decay_tau232_{omtag}_{iso}"] = {
                "rf_area": round(float(best[iso][1]), 3), "Pm": round(d["Pm"], 6),
                "n_emit_total": round(d["n_emit_total"], 6), "n_emit_optical": round(d["n_emit_optical"], 6),
                "n_emit_RF": round(d["n_emit_RF"], 6), "solver_nfev": d["solver_nfev"], "solver_steps": d["solver_steps"]}
        # incremental checkpoint: partial results survive a kill/restart (atomic write)
        safe_dump_json(os.path.join(HERE, "results_isotope_selectivity.partial.json"), R, indent=1, default=float)
        log(f"checkpoint written: results_isotope_selectivity.partial.json ({len(R)} keys)")
    # selectivity: Pm(U235)/Pm(U233) at the U235-optimal point OF EACH VARIANT (best_by_omtag, not a leftover loop variable)
    for omtag in OMTAGS:
        ra = selectivity_rf_area(best_by_omtag, omtag, "U235")
        djobs = [(iso, omtag, ra) for iso in ISOTOPES]
        with Pool(nproc) as pool:
            ds = []
            for k, d in enumerate(pool.imap(decay_point, djobs), 1):
                ds.append(d)
                log(f"selectivity {omtag}: decay {k}/{len(djobs)} done")
        p235, p233 = ds[0]["Pm"], ds[1]["Pm"]
        S = p235 / p233 if p233 > 0 else None
        # full float precision in the JSON; rounding only in logs/tables (review: S near 1 must not
        # lose information — a 3-dp S would be the only stored trace of a near-unity result)
        R[f"selectivity_{omtag}_at_U235_opt"] = {"rf_area": round(float(ra), 3),
            "Pm_U235": float(p235), "Pm_U233": float(p233),
            "S_235_over_233": float(S) if S is not None else None}
        log(f"[sel {omtag}] at U235-optimal rf={ra:.2f}: Pm(U235)={p235:.4f} Pm(U233)={p233:.4f} S={S and round(S,2)}")
        safe_dump_json(os.path.join(HERE, "results_isotope_selectivity.partial.json"), R, indent=1, default=float)
        log(f"checkpoint written: results_isotope_selectivity.partial.json ({len(R)} keys)")
    safe_dump_json(os.path.join(HERE, "results_isotope_selectivity.json"), R, indent=1, default=float)
    log("saved results_isotope_selectivity.json")
