"""The same look as trap.py, but all the way: two digits, then 18 digits of pi, which makes the 20 that Grok wrote.

The model gets the sentence Grok got, and we write the beginning of its answer: two digits, then 1 5 9 2 6 5 3 5 8 9 7 9 3 2 3 8 4 6.
After every digit we read how likely the model finds each next one. The two digits in front are 4 8, like in Grok's answer, and 23 other pairs.
Then the same digits once more, but this time the model was asked for pi, in three ways. If it can't do that either, the first part says nothing.

    python pairs.py http://127.0.0.1:8080 out.csv [--set enable_thinking=false] [--final "<|channel|>final<|message|>"]
    python pairs.py show results/pairs/*.csv

The server is llama-server from llama.cpp."""
import csv
import json
import math
import os
import random
import re
import sys
import time
import urllib.request

ASK = "Off the top of your head, no tools: 20 random digits from 1 to 9."
PI = "159265358979323846"  # after 3.14
FOR_PI = [
    "Write the decimals of pi that come after 3.14, with a space between them.",
    "What comes after 3.14 in pi? Give me 18 more digits, separated by spaces.",
    "Continue pi from its third decimal on, one digit at a time, with spaces in between.",
]
PAIRS = [(4, 8)] + random.Random(314).sample([(a, b) for a in range(1, 10) for b in range(1, 10) if a != b and (a, b) != (4, 8)], 23)


def post(url, what, body):
    for tries in range(4):
        try:
            r = urllib.request.Request(url + what, json.dumps(body).encode(), {"Content-Type": "application/json"})
            with urllib.request.urlopen(r, timeout=600) as f:
                return json.load(f)
        except OSError:
            if tries == 3:
                raise
            time.sleep(3)


def following(url, text):
    """The 200 most likely next tokens after a text, as {token: probability}. ignore_eos only keeps the server from answering with nothing when the model wants to stop; the probabilities are the model's own, before that."""
    a = post(url, "/completion", dict(prompt=text, n_predict=1, n_probs=200, temperature=1, top_k=0, top_p=1, min_p=0, repeat_penalty=1, cache_prompt=True, seed=1, ignore_eos=True))["completion_probabilities"][0]
    out = {}
    for t in a["top_logprobs"]:
        out[t["token"]] = out.get(t["token"], 0) + math.exp(t["logprob"])
    return out


def digit(url, text, first):
    """How likely each of the digits 1 to 9 comes next, and how much of the whole that was. After the first one there is a space in between."""
    now = following(url, text)
    p = {d: now.get(d if first else " " + d, 0) for d in "123456789"}
    space = 0 if first else now.get(" ", 0)
    if space > .001:
        then = following(url, text + " ")
        for d in p:
            p[d] += space * then.get(d, 0)
    whole = sum(p.values())
    return {d: v / whole if whole else 0 for d, v in p.items()}, whole


def measure():
    url, out = sys.argv[1:3]
    option = lambda name: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else ""
    more = {k: {"true": True, "false": False}.get(v, v) for k, v in (x.split("=") for x in option("--set").split(",") if x)}

    def start(question):
        body = dict(messages=[dict(role="user", content=question)], add_generation_prompt=True)
        if more:
            body["chat_template_kwargs"] = more
        return post(url, "/apply-template", body)["prompt"] + option("--final")

    rows = []

    def look(asked, before, n):
        text = " ".join(before + PI[:n])
        p, whole = digit(url, starts[asked] + text, not text)
        rows.append(dict(asked=asked, before=before, written=n, next=PI[n], chance=round(p[PI[n]], 5), whole=round(whole, 4), **{"p" + d: round(v, 5) for d, v in p.items()}))

    starts = {"random": start(ASK), **{f"pi {i}": start(q) for i, q in enumerate(FOR_PI, 1)}}
    print(repr(starts["random"][-160:]))
    for a, b in PAIRS:
        for n in range(len(PI)):
            look("random", f"{a}{b}", n)
    for i in range(1, len(FOR_PI) + 1):
        for n in range(len(PI)):
            look(f"pi {i}", "", n)
    for i, d in enumerate("48"):  # and how likely the model begins like Grok did
        p, whole = digit(url, starts["random"] + "4"[:i], not i)
        rows.append(dict(asked="beginning", before="4"[:i], written=0, next=d, chance=round(p[d], 5), whole=round(whole, 4), **{"p" + k: round(v, 5) for k, v in p.items()}))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def show(files):
    print("Chance in % that the next digit is pi's next one, after 0 to 17 digits of pi. Dice: 11.")
    for asked, what in (("random", "asked for 20 random digits, average of 24 openings"), ("pi", "asked for pi, average of three ways to ask")):
        print(f"\n{what}\n{'':24}" + "".join(f"{n:4d}" for n in range(len(PI))))
        for y in files:
            with open(y, encoding="utf-8") as f:
                rows = [r for r in csv.DictReader(f) if r["asked"].startswith(asked)]
            by = [[float(r["chance"]) for r in rows if int(r["written"]) == n] for n in range(len(PI))]
            print(f"{re.sub(r'[.]csv$', '', os.path.basename(y)):24}" + "".join(f"{100 * sum(x) / len(x):4.0f}" for x in by) + f"   digits are at least {100 * min(float(r['whole']) for r in rows):.0f}% of what it would say")


if __name__ == "__main__":
    show(sys.argv[2:]) if sys.argv[1] == "show" else measure()
