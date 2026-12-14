"""Ring-road traffic simulation for Ten Thousand Runs, episode 1.

Human drivers follow the Intelligent Driver Model (IDM) with small random
acceleration noise. Optional autonomous vehicles (AVs) ignore the noise and
drive at the running average speed of the ring they have seen, while keeping
a safe gap (a simple "follow the average" smoother in the spirit of
Stern et al. 2018).

Everything is vectorised over many runs at once: arrays are (runs, cars).
"""
import numpy as np

CAR_LEN = 4.5  # m


class Params:
    def __init__(self, **kw):
        self.v0 = 14.0      # desired speed, m/s
        self.T = 0.9        # time headway, s
        self.s0 = 1.0       # jam distance, m
        self.a = 0.6        # max acceleration, m/s^2
        self.b = 1.5        # comfortable deceleration, m/s^2
        self.delta = 4.0
        self.noise = 0.35   # std of acceleration noise, m/s^2 (per sqrt(s))
        self.dt = 0.1       # s
        self.av_window = 30.0  # s, averaging window for AV target speed
        self.av_gain = 0.3     # 1/s
        self.av_start = 0.0    # s, AV behaves like a human before this
        self.av_T = 0.6        # s, AV safety time headway
        for k, v in kw.items():
            setattr(self, k, v)


def idm_acc(v, gap, dv, p):
    s_star = p.s0 + np.maximum(0.0, v * p.T + v * dv / (2.0 * np.sqrt(p.a * p.b)))
    return p.a * (1.0 - (v / p.v0) ** p.delta - (s_star / np.maximum(gap, 0.1)) ** 2)


def simulate(n_cars, ring_len, runs=1, seconds=600, p=None, av_mask=None,
             seed=0, record_every=None, half_from=None):
    """Simulate `runs` independent rings with `n_cars` each.

    av_mask: bool array (n_cars,) marking AVs (same in every run).
    record_every: if set, return positions/speeds every k steps for run 0.
    Returns dict with summary metrics per run.
    """
    p = p or Params()
    rng = np.random.default_rng(seed)
    steps = int(seconds / p.dt)
    spacing = ring_len / n_cars
    x = np.tile(np.arange(n_cars) * spacing, (runs, 1)).astype(float)
    x += rng.normal(0, 0.05, x.shape)  # tiny initial imperfection
    gap0 = spacing - CAR_LEN
    # start everyone at the equilibrium speed for this gap (bisection)
    lo, hi = 0.0, p.v0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if 1.0 - (mid / p.v0) ** p.delta - ((p.s0 + mid * p.T) / gap0) ** 2 > 0:
            lo = mid
        else:
            hi = mid
    v = np.full((runs, n_cars), 1.0) * np.asarray(0.5 * (lo + hi)).reshape(-1, 1)
    av = np.zeros(n_cars, bool) if av_mask is None else np.asarray(av_mask, bool)
    win = int(p.av_window / p.dt)
    av_hist = np.zeros((win, runs))  # history of AV speed (first AV only)
    hist_i = 0

    # metrics accumulated over the second half (after transients)
    half = steps // 2 if half_from is None else int(half_from / p.dt)
    sum_v = np.zeros(runs)
    sum_v2 = np.zeros(runs)
    min_v = np.full(runs, np.inf)
    hard_brakes = np.zeros(runs)
    stopped_time = np.zeros(runs)
    count = 0
    rec_x, rec_v = [], []

    for t in range(steps):
        lead_x = np.roll(x, -1, axis=1)
        lead_v = np.roll(v, -1, axis=1)
        gap = (lead_x - x) % ring_len - CAR_LEN
        dv = v - lead_v
        acc = idm_acc(v, gap, dv, p)
        human = ~av if t * p.dt >= p.av_start else np.ones_like(av)
        acc += rng.normal(0, 1.0, v.shape) * p.noise * human
        if av.any():
            av_hist[hist_i % win] = lead_v[:, av][:, 0]
            hist_i += 1
            n = min(hist_i, win)
            target = av_hist[:n].mean(axis=0)[:, None]
            smooth = p.av_gain * (target - v[:, av])
            pa = Params(**{**p.__dict__, 'T': p.av_T, 'a': 1.0, 'v0': p.v0})
            safe = idm_acc(v[:, av], gap[:, av], dv[:, av], pa)
            if t * p.dt >= p.av_start:
                acc[:, av] = np.minimum(smooth, safe)
        acc = np.clip(acc, -6.0, np.max(p.a) * 1.5)
        v = np.maximum(0.0, v + acc * p.dt)
        x = (x + v * p.dt) % ring_len
        if t >= half:
            vm = v.mean(axis=1)
            sum_v += vm
            sum_v2 += (v ** 2).mean(axis=1)
            min_v = np.minimum(min_v, v.min(axis=1))
            hard_brakes += (acc < -2.0).sum(axis=1)
            stopped_time += (v < 1.0).mean(axis=1)
            count += 1
        if record_every and t % record_every == 0:
            rec_x.append(x[0].copy())
            rec_v.append(v[0].copy())

    mean_v = sum_v / count
    std_v = np.sqrt(np.maximum(0, sum_v2 / count - mean_v ** 2))
    out = dict(mean_v=mean_v, std_v=std_v, min_v=min_v,
               hard_brakes_per_car_min=hard_brakes / n_cars / (count * p.dt / 60),
               stopped_share=stopped_time / count)
    if record_every:
        out["x"] = np.array(rec_x)
        out["v"] = np.array(rec_v)
    return out


if __name__ == "__main__":
    import time
    t0 = time.time()
    r = simulate(22, 230.0, runs=4, seconds=300)
    print({k: np.round(v, 2) for k, v in r.items()}, round(time.time() - t0, 1), "s")
