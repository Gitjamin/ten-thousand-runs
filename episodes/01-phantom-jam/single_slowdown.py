"""Controlled demo from episode 1: one driver eases off once.

No random noise here. 22 cars drive in perfect equilibrium until one driver
brakes gently (-1.2 m/s^2) for 1.5 seconds. The script prints how low each
following driver's speed dips, and how the dip grows lap after lap until the
ring is at a standstill.

Run:  python single_slowdown.py
"""
import numpy as np

from ring import CAR_LEN, Params, idm_acc

p = Params(T=0.6, s0=1.0, a=0.6)
N, L, dt = 22, 230.0, 0.05
gap0 = L / N - CAR_LEN

# equilibrium speed for this spacing (bisection)
lo, hi = 0.0, p.v0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    if 1 - (mid / p.v0) ** 4 - ((p.s0 + mid * p.T) / gap0) ** 2 > 0:
        lo = mid
    else:
        hi = mid

x = np.arange(N) * (L / N)
v = np.full(N, 0.5 * (lo + hi))
rec = []
for k in range(int(400 / dt)):
    t = k * dt
    gap = (np.roll(x, -1) - x) % L - CAR_LEN
    acc = idm_acc(v, gap, v - np.roll(v, -1), p)
    if 3.0 <= t < 4.5:
        acc[21] = -1.2  # the one driver who eases off
    v = np.maximum(0, v + acc * dt)
    x = (x + v * dt) % L
    rec.append(v.copy())
rec = np.array(rec) * 3.6  # km/h

cruise = rec[0].mean()
print(f"cruising speed: {cruise:.1f} km/h")
# Watch one driver further down the line (car 10, the one shown in the video):
# every time the slowdown comes around, the dip is deeper.
car = rec[:, 10]
w = int(5 / dt)
print("each time the slowdown reaches car 10, its speed dips to:")
k = w
while k < len(car) - w:
    if car[k] < cruise - 0.3 and car[k] == car[k - w:k + w].min():
        print(f"  {k * dt:5.0f} s: {car[k]:5.1f} km/h")
        if car[k] < 0.5:
            break
        k += w
    k += 1
full_stop = np.where(rec.min(axis=1) < 0.5)[0]
if len(full_stop):
    print(f"first full stop on the ring at about {full_stop[0] * dt:.0f} s")
np.save("single_slowdown.npy", rec)
