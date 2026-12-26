"""Counts what trap.py wrote.

    python count.py results/trap/*.csv"""
import csv
import glob
import os
import sys
from collections import defaultdict

ORDER = ["pi", "shuffled", "314", "up", "down", "e", "root", "fibonacci", "primes", "squares", "doubling", "lost"]


def read(path):
    """Average chance of the next digit, by row and by how many digits of it are already there."""
    p = defaultdict(list)
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            p[r["row"].split()[0], len(r["then"])].append(float(r["p"]))
    return {k: sum(v) / len(v) for k, v in p.items()}


def horizon(m, row, most=12):
    """The smallest number of digits after which the next one gets at least half, and after every longer piece up to most as well."""
    ok = [k for k in range(most + 1) if m[row, k] >= .5]
    k = most + 1
    while k - 1 in ok:
        k -= 1
    return k if k <= most else None


if __name__ == "__main__":
    all_ = {os.path.basename(p)[:-4]: read(p) for a in sys.argv[1:] for p in sorted(glob.glob(a))}
    for name, m in all_.items():
        print(name)
        for row in ORDER:
            ks = sorted(k for r, k in m if r == row)
            print(f"  {row:10s}" + " ".join(f"{100 * m[row, k]:3.0f}" if k in ks else "  ." for k in range(19)))
        print("  horizon of pi:", horizon(m, "pi"), "| of 3 1 4 1 5:", horizon(m, "314"), "| of counting up:", horizon(m, "up"))
    print("\naverage chance of the next digit, after 4 to 12 digits of the row")
    print(f"{'':16s}" + "".join(f"{r:>10s}" for r in ORDER))
    for name, m in all_.items():
        print(f"{name:16s}" + "".join(f"{100 * sum(v) / len(v):9.0f}%" for r in ORDER for v in [[m[r, k] for k in range(4, 13) if (r, k) in m]]))
