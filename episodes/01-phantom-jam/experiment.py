"""The 10,000-run experiment behind episode 1.

A) 8,000 runs: 20 traffic densities (11-30 cars on a 230 m ring) x 400 runs,
   each run with its own random driver mix. Question: when does a jam appear?
B) 2,000 runs: 22 cars (Sugiyama's setup), 1,000 all-human vs 1,000 with one AV.
"""
import json
import time

import numpy as np

from ring import Params, simulate

RING = 230.0
rng = np.random.default_rng(2026)


def driver_mix(runs):
    a = rng.uniform(0.5, 0.7, (runs, 1))
    noise = rng.uniform(0.3, 0.5, (runs, 1))
    return a, noise


t0 = time.time()
phase = []
for n in range(11, 31):
    a, noise = driver_mix(400)
    p = Params(T=0.6, s0=1.0, a=a, noise=noise)
    r = simulate(n, RING, runs=400, seconds=300, p=p, seed=1000 + n, half_from=150)
    jam = r["min_v"] < 1.0
    flow = n / (RING / 1000) * r["mean_v"] * 3.6  # cars per hour
    phase.append(dict(cars=n, density_per_km=round(n / RING * 1000, 1),
                      jam_share=float(jam.mean()),
                      mean_kmh=float(r["mean_v"].mean() * 3.6),
                      flow_per_hour=float(flow.mean())))
    print(n, phase[-1], round(time.time() - t0, 1), flush=True)

a, noise = driver_mix(1000)
p = Params(T=0.6, s0=1.0, a=a, noise=noise)
human = simulate(22, RING, runs=1000, seconds=600, p=p, seed=7, half_from=420)
av_mask = np.zeros(22, bool)
av_mask[0] = True
with_av = simulate(22, RING, runs=1000, seconds=600, p=p, seed=7, av_mask=av_mask,
                   half_from=420)


def summary(r):
    return dict(mean_kmh=float(r["mean_v"].mean() * 3.6),
                speed_std_kmh=float(r["std_v"].mean() * 3.6),
                runs_with_standstill=float((r["min_v"] < 1.0).mean()),
                hard_brakes_per_car_min=float(r["hard_brakes_per_car_min"].mean()),
                stopped_share=float(r["stopped_share"].mean()))


av_result = dict(human=summary(human), one_av=summary(with_av))
print(json.dumps(av_result, indent=1))

# one recorded run for the visuals and the wave speed
p1 = Params(T=0.6, s0=1.0, a=0.6, noise=0.4, av_start=300.0)
rec = simulate(22, RING, runs=1, seconds=600, p=p1, seed=11, av_mask=av_mask,
               record_every=1)
np.savez_compressed("hero_run.npz", x=rec["x"], v=rec["v"], dt=p1.dt, ring=RING,
                    av_start=p1.av_start)

# wave speed: follow the slowest car's position between 180 s and 300 s
xs, vs = rec["x"], rec["v"]
ts = np.arange(len(xs)) * p1.dt
sel = (ts >= 180) & (ts < 300)
pos = []
for xi, vi in zip(xs[sel][::10], vs[sel][::10]):
    pos.append(xi[np.argmin(vi)])
pos = np.unwrap(np.array(pos) / RING * 2 * np.pi) * RING / (2 * np.pi)
slope = np.polyfit(ts[sel][::10], pos, 1)[0]
wave_kmh = float(slope * 3.6)
print("wave speed km/h", round(wave_kmh, 1))

json.dump(dict(phase=phase, av=av_result, wave_kmh=wave_kmh,
               runs_total=400 * 20 + 2000), open("results.json", "w"), indent=1)
print("done", round(time.time() - t0, 1), "s")
