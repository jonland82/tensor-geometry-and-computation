"""Shared plotting and exact arithmetic helpers."""
from pathlib import Path
from fractions import Fraction
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
PLOTS = ROOT / "plots"
DATA = ROOT / "data"
PLOTS.mkdir(exist_ok=True)
DATA.mkdir(exist_ok=True)
plt.rcParams.update({"figure.dpi": 140, "savefig.dpi": 180,
    "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": .18, "figure.constrained_layout.use": True})

def save(fig, name):
    fig.savefig(PLOTS / f"{name}.png")
    fig.savefig(PLOTS / f"{name}.svg")
    plt.close(fig)

def write_json(name, value):
    (DATA / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")

def exact_rank(matrix):
    a = [[Fraction(int(x)) for x in row] for row in matrix]
    pivot = 0
    for col in range(len(a[0])):
        row = next((i for i in range(pivot, len(a)) if a[i][col]), None)
        if row is None:
            continue
        a[pivot], a[row] = a[row], a[pivot]
        scale = a[pivot][col]
        a[pivot] = [v / scale for v in a[pivot]]
        for i in range(pivot + 1, len(a)):
            scale = a[i][col]
            a[i] = [x - scale*y for x, y in zip(a[i], a[pivot])]
        pivot += 1
        if pivot == len(a):
            break
    return pivot
