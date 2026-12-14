"""Extra runs shown in episode 1, added to results.json.

1) The "hero" run seen on screen: 22 human drivers, one of them becomes an
   autonomous car (AV) at t = 360 s. Records every step to hero_run.npz and
   notes when the first and last standstill happen.
2) "Cure, not prevention": 300 runs where the AV only switches on at 360 s,
   after the jam has formed. Measured from 600 s to 900 s.

Run after experiment.py:  python extra_runs.py
"""
import json

import numpy as np

from ring import Params, simulate

RING = 230.0
av = np.zeros(22, bool)
av[0] = True

# 1) hero run
p = Params(T=0.6, s0=1.0, a=0.6, noise=0.4, av_start=360.0)
r = simulate(22, RING, runs=1, seconds=900, p=p, seed=11, av_mask=av, record_every=1)
np.savez_compressed("hero_run.npz", x=r["x"], v=r["v"], dt=p.dt, ring=RING, av_start=360.0)
v = r["v"]
t = np.arange(len(v)) * p.dt
stopped = (v < 1.0).any(axis=1)
first_stop, last_stop = float(t[stopped][0]), float(t[stopped][-1])
print("hero run: first standstill", round(first_stop, 1), "s, last standstill", round(last_stop, 1), "s")

# 2) AV switched on mid-jam
rng = np.random.default_rng(99)
a = rng.uniform(0.5, 0.7, (300, 1))
noise = rng.uniform(0.3, 0.5, (300, 1))
pc = Params(T=0.6, s0=1.0, a=a, noise=noise, av_start=360.0)
cure = simulate(22, RING, runs=300, seconds=900, p=pc, seed=21, av_mask=av, half_from=600)
cure_s = dict(mean_kmh=float(cure["mean_v"].mean() * 3.6),
              std_kmh=float(cure["std_v"].mean() * 3.6),
              runs_with_standstill=float((cure["min_v"] < 1).mean()))
print("AV switched on mid-jam:", {k: round(x, 2) for k, x in cure_s.items()})

res = json.load(open("results.json"))
res["cure"] = cure_s
res["hero"] = dict(first_stop=first_stop, last_stop=last_stop)
json.dump(res, open("results.json", "w"), indent=1)
