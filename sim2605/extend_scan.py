"""Cron worker: extends the parameter scan each run and logs progress.

Run by the scheduled loop; appends a one-line summary to progress.log and
rewrites results_ext.json with the accumulated grid.
"""
import json, os, datetime
import numpy as np
from sim import System

HERE = os.path.dirname(os.path.abspath(__file__))
res_path = os.path.join(HERE, "results_ext.json")
log_path = os.path.join(HERE, "progress.log")

grid = []
if os.path.exists(res_path):
    with open(res_path) as f:
        grid = json.load(f).get("grid", [])

seen = {(g["Jg"], g["Jm"], g["I"]) for g in grid}
n_new = 0
# widen the grid each run: Jg up to 10, I up to 9/2, all dJ in {-1,0,1}
for Jg in [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8, 9, 10]:
    for dJ in [-1, 0, 1]:
        Jm = Jg + dJ
        if Jm < 0.5:
            continue
        for I in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5]:
            if (Jg, Jm, I) in seen:
                continue
            s = System(Jg, Jm, I)
            if s.n_channels == 0:
                continue
            pm = s.Pm_dephased(np.pi)
            # quick area optimization on a coarse grid
            areas = np.linspace(0.1, 2 * np.pi, 64)
            vals = s.Pm_dephased_scan_area(areas)
            i = int(np.argmax(vals))
            grid.append(dict(Jg=Jg, Jm=Jm, I=I, nch=s.n_channels, Pm_pi=round(pm, 4),
                             Pm_max=round(vals[i], 4), theta_opt=round(float(areas[i]), 3)))
            n_new += 1

if n_new == 0:
    # grid exhausted: convergence test — refine pulse area of top systems on a
    # very fine grid and record how much Pm_max moved (should be ~0 if converged)
    grid.sort(key=lambda g: -g["Pm_max"])
    areas = np.linspace(0.05, 2 * np.pi, 4001)
    max_change = 0.0
    for g in grid[:25]:
        s = System(g["Jg"], g["Jm"], g["I"])
        vals = s.Pm_dephased_scan_area(areas)
        i = int(np.argmax(vals))
        max_change = max(max_change, abs(vals[i] - g["Pm_max"]))
        g["Pm_max"] = round(vals[i], 5)
        g["theta_opt"] = round(float(areas[i]), 4)
    n_new = -1  # marker: polish pass
    globals()["max_change"] = max_change

grid.sort(key=lambda g: -g["Pm_max"])
out = dict(updated=datetime.datetime.now().isoformat(timespec="seconds"),
           n_total=len(grid), n_new_this_run=n_new,
           top10=grid[:10], grid=grid)
with open(res_path, "w") as f:
    json.dump(out, f, indent=1)

pms = [g["Pm_pi"] for g in grid if g["I"] > 0]
extra = f" | max|dPm_max| on 4001-pt grid: {globals().get('max_change', float('nan')):.2e}" if n_new == -1 else ""
line = (f"[{out['updated']}] grid n={len(grid)} (+{n_new}) | "
        f"Pm_pi(I>0) range [{min(pms):.3f},{max(pms):.3f}]{extra} | top: " +
        "; ".join(f"Jg={g['Jg']},Jm={g['Jm']},I={g['I']}:{g['Pm_max']:.4f}@{g['theta_opt']:.3f}" for g in grid[:5]) +
        "\n")
with open(log_path, "a") as f:
    f.write(line)
print(line, end="")
