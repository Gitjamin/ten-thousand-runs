"""Draw the two charts in this folder's README from results.json.

Run:  python make_figures.py   (needs matplotlib)
"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BG, INK, QUIET, GRID = "#0A0D12", "#EDEFF2", "#8A94A3", "#1E242E"
RED, AMBER, BASE = "#FF4040", "#FFBE32", "#5B6575"

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 13,
    "figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "axes.edgecolor": GRID, "axes.labelcolor": QUIET, "text.color": INK,
    "xtick.color": QUIET, "ytick.color": QUIET, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 1, "axes.axisbelow": True,
})

res = json.load(open("results.json"))


def tidy(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis="x", visible=False)


# 1) share of runs with a standstill, by number of cars on the ring
phase = res["phase"]
cars = [p["cars"] for p in phase]
jam = [p["jam_share"] * 100 for p in phase]
fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
ax.bar(cars, jam, width=0.72, color=RED, zorder=2)
for c, j in zip(cars, jam):
    if 0 < j < 100:
        ax.annotate(f"{j:.1f}%" if j < 10 else f"{j:.0f}%", (c, j), xytext=(0, 6), textcoords="offset points",
                    ha="center", color=INK, fontsize=12)
ax.set_xticks(cars)
ax.set_ylim(0, 108)
ax.set_yticks([0, 25, 50, 75, 100], ["0%", "25%", "50%", "75%", "100%"])
ax.set_xlabel("cars on a 230 m ring")
tidy(ax)
fig.text(0.06, 0.95, "Runs that ended in a standstill", fontsize=17, weight="bold", color=INK)
fig.text(0.06, 0.905, "400 runs per bar, 8,000 runs in total. 22 cars is Sugiyama's setup.",
         fontsize=12, color=QUIET)
fig.subplots_adjust(left=0.06, right=0.98, top=0.85, bottom=0.12)
fig.savefig("figures/tipping_point.png")
plt.close(fig)

# 2) average speed with 22 cars: humans only vs one autonomous car
names = ["22 human drivers,\nno autonomous car", "One autonomous car,\nswitched on mid-jam", "One autonomous car\nfrom the start"]
speed = [res["av"]["human"]["mean_kmh"], res["cure"]["mean_kmh"], res["av"]["one_av"]["mean_kmh"]]
stand = [res["av"]["human"]["runs_with_standstill"], res["cure"]["runs_with_standstill"],
         res["av"]["one_av"]["runs_with_standstill"]]
runs = ["1,000 runs", "300 runs", "1,000 runs"]
fig, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
ax.bar(range(3), speed, width=0.56, color=[BASE, AMBER, AMBER], zorder=2)
for i, s in enumerate(speed):
    ax.annotate(f"{s:.1f} km/h", (i, s), xytext=(0, 8), textcoords="offset points",
                ha="center", color=INK, fontsize=15, weight="bold")
labels = [f"{nm}\n\nstandstill in {st * 100:.0f}% of {n}" for nm, st, n in zip(names, stand, runs)]
ax.set_xticks(range(3), labels, fontsize=12)
ax.set_ylim(0, 32)
ax.set_ylabel("average speed, km/h")
tidy(ax)
fig.text(0.06, 0.95, "One calm car in 22", fontsize=17, weight="bold", color=INK)
fig.text(0.06, 0.905, "Average speed once the ring has settled. Same drivers, same road.",
         fontsize=12, color=QUIET)
fig.subplots_adjust(left=0.08, right=0.98, top=0.85, bottom=0.24)
fig.savefig("figures/one_calm_car.png")
plt.close(fig)
print("wrote figures/tipping_point.png and figures/one_calm_car.png")
