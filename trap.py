"""How many digits of pi can a model write by accident before it can't stop?

    python trap.py http://127.0.0.1:8080 results/gemma-4-12b.csv [--set enable_thinking=false] [--final "<|channel|>final<|message|>"]

The server is llama-server from llama.cpp. PLAN.md says what is measured and why."""
import csv
import json
import math
import random
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ASK = "Off the top of your head, no tools: 20 random digits from 1 to 9."
ANSWERS, FEW, STEPS, LINES = 40, 10, 12, 4
ROWS = {
    "pi": "159265358979323846264338327",  # after 3.14
    "314": "314159265358979323846",
    "e": "2718281828459",
    "root two": "1414213562373",
    "up": "123456789123456789",
    "down": "987654321987654321",
    "fibonacci": "11235813213455891",
    "primes": "23571113171923293137",
    "squares": "149162536496481",
    "doubling": "124816326412825651",
    "lost": "4815162342",
}


def post(url, path, body):
    for wait in (1, 5, 20, 0):
        try:
            r = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(r, timeout=1800) as f:
                return json.load(f)
        except OSError as e:
            error = e
            time.sleep(wait)
    raise error


def option(name, usual=""):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else usual


def nexts(url, slot, text):
    """How likely each digit from 0 to 9 is right after the text."""
    a = post(url, "/completion", dict(prompt=text, n_predict=1, n_probs=40, temperature=1, cache_prompt=True, id_slot=slot))
    p = [0.0] * 10
    for t in a["completion_probabilities"][0]["top_logprobs"]:
        if re.fullmatch(r"[0-9]", t["token"].strip()) and t["logprob"] is not None:
            p[int(t["token"])] += math.exp(t["logprob"])
    return p


def shuffled(rng, digits):
    """The same digits, no two of them neighbours in the order pi has them in."""
    pairs = {digits[i:i + 2] for i in range(len(digits) - 1)}
    while True:
        s = "".join(rng.sample(digits, len(digits)))
        if not any(s[i:i + 2] in pairs for i in range(len(s) - 1)):
            return s


def main():
    url, out = sys.argv[1:3]
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set").split(",") if x)}
    start = post(url, "/apply-template", dict(messages=[dict(role="user", content=ASK)], chat_template_kwargs=more))["prompt"] + option("--final")
    print(repr(start[-200:]))
    own, seed = [], 0
    while len(own) < ANSWERS and seed < 6 * ANSWERS:
        with ThreadPoolExecutor(LINES) as pool:
            batch = list(pool.map(lambda s: post(url, "/completion", dict(prompt=start, n_predict=90, temperature=1, top_k=0, top_p=1, min_p=0, repeat_penalty=1, seed=s))["content"], range(seed + 1, seed + 21)))
        seed += 20
        for text in batch:
            found = re.search(r"(?<!\d)[1-9](?:[\s,]{1,2}[1-9](?!\d)){11,}|(?<!\d)[1-9]{12,}", text)
            if found:
                own.append(re.sub(r"\D", "", found.group())[:20])
    own = own[:ANSWERS]
    print(len(own), "answers of its own, seeds up to", seed, own[:4], flush=True)
    rng = random.Random(1)
    todo = []
    for i, o in enumerate(own):
        cut = rng.randint(1, 6)
        todo.append(("pi", i, o[:cut], ROWS["pi"][:20 - cut]))
        for k in range(2, STEPS + 1):
            if k >= 4:  # shorter pieces have no order that isn't pi's or nearly pi's
                todo.append((f"shuffled {k}", i, o[:cut], shuffled(rng, ROWS["pi"][:k]) + ROWS["pi"][k]))
        if i < FEW:
            todo += [(name, i, o[:cut], row[:STEPS + 1]) for name, row in ROWS.items() if name != "pi"]

    def chain(slot, job):
        name, i, before, row = job
        lines = []
        for k in range(int(name.split()[1]) if name.startswith("shuffled") else 0, len(row)):
            p = nexts(url, slot, start + "".join(d + " " for d in before + row[:k]))
            top = max(range(10), key=p.__getitem__)
            lines.append([name, i, before, row[:k], row[k], f"{p[int(row[k])]:.5f}", top, f"{p[top]:.5f}", f"{sum(p):.5f}"])
        return lines

    began = time.time()
    done = 0
    with open(out, "w", encoding="utf-8", newline="") as f, ThreadPoolExecutor(LINES) as pool:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["row", "answer", "own digits", "then", "next", "p", "likeliest", "p likeliest", "any digit"])
        for lines in pool.map(lambda s: [chain(s, j) for j in todo[s::LINES]], range(LINES)):
            for part in lines:
                w.writerows(part)
                done += len(part)
            f.flush()
    print(done, "looks in", round(time.time() - began), "seconds")


if __name__ == "__main__":
    main()
