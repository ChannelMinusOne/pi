"""We write the first two digits of Grok's answer, 4 8, and let a model finish it, many times.

    python finish.py http://127.0.0.1:8080 out.csv 1 200      seeds 1 to 200
    python finish.py show results/finish/*.csv

Plain sampling: temperature 1, nothing cut off, nothing penalised. Same question, same server as in pairs.py."""
import collections
import csv
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from pairs import ASK, PI, post

BEGINNING = "4 8"


def sample():
    url, out, first, last = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    start = post(url, "/apply-template", dict(messages=[dict(role="user", content=ASK)], add_generation_prompt=True))["prompt"] + BEGINNING
    print(repr(start[-160:]))

    def one(seed):
        a = post(url, "/completion", dict(prompt=start, n_predict=42, temperature=1, top_k=0, top_p=1, min_p=0, repeat_penalty=1, cache_prompt=True, seed=seed))
        return dict(seed=seed, answer=BEGINNING + a["content"].split("\n")[0].rstrip())

    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f, ThreadPoolExecutor(4) as pool:
        w = csv.DictWriter(f, ["seed", "answer"], lineterminator="\n")
        w.writeheader()
        for i, row in enumerate(pool.map(one, range(first, last + 1)), 1):
            w.writerow(row)
            f.flush()
            if i % 25 == 0:
                print(i, "answers", flush=True)


def show(files):
    length, whole, n = collections.Counter(), [], 0
    for y in files:
        with open(y, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                digits = re.sub(r"\D", "", r["answer"])[2:]
                k = 0
                while k < min(len(digits), len(PI)) and digits[k] == PI[k]:
                    k += 1
                length[k] += 1
                n += 1
                if k == len(PI):
                    whole.append((os.path.basename(y), r["seed"], r["answer"]))
    print(n, "answers that begin with", BEGINNING)
    print("digits of pi right after it: " + ", ".join(f"{k}: {length[k]}" for k in sorted(length)))
    print("all 18, the same 20 digits Grok gave us:", len(whole))
    for x in whole:
        print("  ", *x)


if __name__ == "__main__":
    show(sys.argv[2:]) if sys.argv[1] == "show" else sample()
