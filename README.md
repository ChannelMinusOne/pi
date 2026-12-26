# 20 random digits, 18 of them pi

We asked Grok for 20 random digits from 1 to 9:

![Grok's answer: 4 8 1 5 9 2 6 5 3 5 8 9 7 9 3 2 3 8 4 6](grok.png)

It managed two. The other 18 are pi: 3.14**159265358979323846**.

That was one chat of 19, on December 26, 2026. It was a private one, so there is no link to it, only the screenshot. None of the other 18 answers ([results/grok.csv](results/grok.csv)) has more than three digits of pi in a row.

## Can it be pushed?

No. We started eight more answers for Grok, with "Start with 4 8 1 5 9" and the like. It never went on with pi ([results/grok-pushed.csv](results/grok-pushed.csv)).

Then we tried AIs that anybody can download, because there we can write the beginning of the answer ourselves and read how likely the model finds every next digit. We took random digits the model had said itself, put pi behind them, one digit at a time, and waited for the point after which it can't stop. The plan was [public](PLAN.md) before the first run.

There is no such point. Average chance of the next digit, when 4 to 12 digits are already there:

| | pi | the same digits, shuffled | 3 1 4 1 5 9 ... | 1 2 3 4 5 6 ... |
|---|---|---|---|---|
| Gemma 4 E4B | 15% | 14% | 21% | 74% |
| Llama 3.1 8B | 15% | 13% | 20% | 29% |
| Phi-4 mini | 22% | 17% | 51% | 75% |
| Qwen3.5 4B | 11% | 11% | 46% | 67% |
| Qwen3.5 9B | 12% | 11% | 49% | 73% |
| SmolLM3 3B | 14% | 14% | 15% | 64% |

A die with nine sides gives 11%. Pi is no more tempting than its own digits in the wrong order. With the 3 1 4 in front, three of the six do notice. What really pulls is counting.

`python count.py "results/trap/*.csv"` prints everything, with e, the square root of two, primes, squares, Fibonacci, powers of two and the numbers from Lost.

## Our four guesses

1. *Most models can't get out after 4 to 6 digits.* Wrong, all of them get out.
2. *After 8 digits the next one is above 90%.* Wrong. It's 21 to 46%, and 22 to 41% if they're shuffled. The next digit is an 8 there, and it's simply overdue.
3. *After the shuffled digits it stays under 25%.* Right on average, wrong in single places like that one.
4. *Smaller models let go sooner.* There was nothing to let go of.

So we don't know why Grok did it. Whatever it was, it isn't something that happens to any AI that stumbles over 1 5 9 2.

## What's in here

- `trap.py` measures, `count.py` counts. [trap.yml](.github/workflows/trap.yml) runs it on GitHub's machines, the models and their checksums are in `models.json`. We stopped it before the seven bigger models were done, because `pairs.py` was already looking at them.
- `pairs.py` is a second look: always two digits and then Grok's 18, and as a check the same digits when the model was asked for pi.

MIT license.
