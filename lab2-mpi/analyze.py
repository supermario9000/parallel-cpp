# Usage: python3 analyze.py results.csv <prefix>
# Takes the median of repeats, computes speedups and efficiency, draws the chart.
import csv
import sys
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

path, prefix = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(path)))
procs = sorted({int(r["procs"]) for r in rows})


def med(p, col):
    return median(float(r[col]) for r in rows if int(r["procs"]) == p)


print(f"Distinct solutions across all runs: {({r['solution'] for r in rows})}")
print("procs | matrix s | search s | total s | S_matrix | S_search | S_total | E_total")
sp = {c: [] for c in ("matrix", "search", "total")}
for p in procs:
    for c in sp:
        sp[c].append(med(1, c) / med(p, c))
    print(f"{p:5d} | {med(p, 'matrix'):8.3f} | {med(p, 'search'):8.3f} | {med(p, 'total'):7.3f} | "
          f"{sp['matrix'][-1]:8.3f} | {sp['search'][-1]:8.3f} | {sp['total'][-1]:7.3f} | {sp['total'][-1] / p:7.3f}")

plt.figure(figsize=(6, 4.5))
plt.plot(procs, procs, "k--", label="Tiesinis pagreitėjimas")
plt.plot(procs, sp["matrix"], "^-", label="Atstumų matricos")
plt.plot(procs, sp["search"], "o-", label="Sprendinio paieškos")
plt.plot(procs, sp["total"], "s-", label="Viso algoritmo")
plt.xticks(procs)
plt.xlabel("Procesų skaičius")
plt.ylabel("Pagreitėjimas S(p)")
plt.title("MPI (paskirstytos atminties) algoritmas")
plt.grid(alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(f"{prefix}_chart.png", dpi=150)
print(f"saved {prefix}_chart.png")
