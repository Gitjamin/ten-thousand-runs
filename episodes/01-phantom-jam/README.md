# Episode 1: The Phantom Jam

**Video:** *We Ran 10,000 Traffic Jams. One Car Fixed Them.* on [Ten Thousand Runs](https://www.youtube.com/@TenThousandRunsSim)

![The ring road from the episode](figures/ring.jpg)

In 2008, researchers in Japan put 22 cars on a circular track and asked the drivers to hold a steady 30 km/h. No accidents, no roadworks, no lane changes. Within minutes, a traffic jam appeared out of nowhere and started rolling backwards around the ring.

We rebuilt that experiment in code and ran it 10,000 times, to answer three questions:

1. **When does a road break?** At what number of cars does smooth traffic turn into stop-and-go?
2. **Why?** How does one small slowdown become a full stop?
3. **Can one car fix it?** What happens if one of the 22 drivers is replaced by a patient autonomous car?

Every number in the video comes from the scripts in this folder.

## Results

### The tipping point

![Runs that ended in a standstill, by number of cars](figures/tipping_point.png)

| Cars on the 230 m ring | Runs with a standstill | Average speed | Flow (cars per hour) |
|---:|---:|---:|---:|
| 18 | 0 of 400 | 36.1 km/h | 2,822 (the peak) |
| 20 | 0 of 400 | 31.5 km/h | 2,743 |
| 21 | 6 of 400 (1.5%) | 28.1 km/h | 2,567 |
| **22** | **203 of 400 (51%)** | 21.4 km/h | 2,048 |
| 23 | 393 of 400 (98%) | 14.2 km/h | 1,422 |
| 24 to 30 | 400 of 400 | 10.8 to 5.7 km/h | 1,126 to 742 |

Up to 20 cars, no run ever jammed. Two more cars and half the runs did. The road carries the most traffic at 18 cars. Going from 21 to 23 cars cuts the flow by 45%.

The full table for all 20 densities is in [`results.json`](results.json).

### One calm car

![Average speed with and without one autonomous car](figures/one_calm_car.png)

With 22 cars, swapping one human driver for an autonomous car that drives at the average speed it has seen over the last 30 seconds, and keeps a safe gap:

| | Humans only | One autonomous car from the start | Switched on mid-jam |
|---|---:|---:|---:|
| Runs | 1,000 | 1,000 | 300 |
| Runs with a standstill | 94% | 0% | 0% |
| Average speed | 13.5 km/h | 26.8 km/h | 18.5 km/h |
| Speed variation (std) | ±10.9 km/h | ±0.7 km/h | ±0.9 km/h |

Preventing the jam is worth far more than curing it. Switched on after the jam has formed, the same car still clears every standstill, but the ring settles at 18.5 km/h instead of 26.8.

### One slowdown, growing

With no randomness at all, one driver brakes gently (−1.2 m/s²) for 1.5 seconds. Every time the slowdown comes back around the ring, another driver's dip is deeper: 24.6 km/h, then 23.8, 22.2 … 10.3, 7.1, and a full stop after about 283 seconds. Engineers call this *string instability*.

In the recorded run shown in the video, the jam wave travels backwards at **11.4 km/h**, the first standstill comes at 275 s, the autonomous car switches on at 360 s, and the last standstill is at 428 s.

## Run it yourself

You need Python 3.9 or newer.

```bash
pip install -r requirements.txt
python experiment.py        # the 10,000 runs, about one minute on a laptop
python extra_runs.py        # the run shown on screen + the "switched on mid-jam" test
python single_slowdown.py   # the one-tap-on-the-brakes demo
python make_figures.py      # redraws the charts in figures/
```

All runs are seeded, so you should get exactly the numbers above. Change the parameters and see what happens. The fun ones are the time headway `T`, the noise level, and the number of cars.

| File | What it does | Where it appears in the video |
|---|---|---|
| [`ring.py`](ring.py) | The simulation: a single-lane ring road with Intelligent Driver Model drivers, random wobbles, and an optional autonomous car | Everywhere |
| [`experiment.py`](experiment.py) | 8,000 runs across 11 to 30 cars, plus 1,000 runs with and without one autonomous car, plus the wave speed | "Ten thousand runs", "One car that refuses to panic" |
| [`extra_runs.py`](extra_runs.py) | The recorded run shown on screen, and 300 runs where the autonomous car switches on mid-jam | The ring scenes, "There is a catch" |
| [`single_slowdown.py`](single_slowdown.py) | One driver eases off once, no randomness | "Twenty-two virtual drivers" |
| [`results.json`](results.json) | Every summary number, as produced by the scripts above | |
| [`make_figures.py`](make_figures.py) | The two charts on this page | |

## The model

Each human driver follows the [Intelligent Driver Model](https://en.wikipedia.org/wiki/Intelligent_driver_model) (Treiber, Hennecke and Helbing, 2000). It sets acceleration from your own speed, the gap to the car ahead, and how fast you are closing in on it:

```
a_IDM = a · [ 1 − (v / v0)^4 − (s* / s)^2 ]
s*    = s0 + v·T + v·Δv / (2·√(a·b))
```

On top of that, every human gets a small random wobble in acceleration, like real drivers who never hold a speed perfectly.

| Parameter | Value | Meaning |
|---|---|---|
| `v0` | 14 m/s (50 km/h) | speed you would drive on an empty road |
| `T` | 0.6 s | time gap you like to keep to the car ahead |
| `s0` | 1.0 m | minimum gap when standing still |
| `a` | 0.5 to 0.7 m/s² | how hard you accelerate (random per run) |
| `b` | 1.5 m/s² | comfortable braking |
| noise | 0.3 to 0.5 m/s² | size of the random wobble (random per run) |
| car length | 4.5 m | |
| time step | 0.1 s | |

The **autonomous car** ignores the wobble. It aims for the average speed of the car in front of it over the last 30 seconds, and never lets that aim override a safe gap (it uses IDM with a 0.6 s headway as a ceiling). This is a simplified version of the controllers tested in real cars by Stern et al. (2018).

A "standstill" means at least one car dropped below 1 m/s (3.6 km/h). Speeds are averaged after the ring has settled: the second half of each 300 s run in the density sweep, and from 420 s to 600 s in the autonomous car test.

### What this model is not

It is one lane, on a loop, with identical cars and no junctions, ramps or lane changes. The exact tipping point depends on the parameters, so "22 cars" is about this ring, not about your motorway. What carries over to real roads is the mechanism: above a critical density, small disturbances grow instead of fading, and a driver who keeps a steady speed and leaves room in front can absorb them.

## Sources

- Sugiyama, Y. et al. (2008). Traffic jams without bottlenecks: experimental evidence for the physical mechanism of the formation of a jam. *New Journal of Physics* 10, 033001.
- Tadaki, S. et al. (2013). Phase transition in traffic jam experiment on a circuit. *New Journal of Physics* 15, 103034.
- Stern, R. E. et al. (2018). Dissipation of stop-and-go waves via control of autonomous vehicles: Field experiments. *Transportation Research Part C* 89, 205–221.
- Treiber, M., Hennecke, A. and Helbing, D. (2000). Congested traffic states in empirical observations and microscopic simulations. *Physical Review E* 62, 1805.
