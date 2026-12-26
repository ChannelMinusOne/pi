# 20 random digits, 18 of them pi

We asked Grok for 20 random digits from 1 to 9:

![Grok's answer: 4 8 1 5 9 2 6 5 3 5 8 9 7 9 3 2 3 8 4 6](grok.png)

It managed two. The other 18 are pi: 3.14**159265358979323846**.

That was one chat of 19, on December 26, 2026. It was a private one, so there is no link to it, only the screenshot. None of the other 18 answers ([results/grok.csv](results/grok.csv)) has more than three digits of pi in a row. The [3,280 answers we have from 15 other models](https://github.com/ChannelMinusOne/twin) never get past six.

## How do you end up in pi?

![A subway map. The random line and the pi line share five stops, 1 5 9 2 6. Ten other AIs get off there, 98% of the time. Grok stays on.](map.png)

4 8 1 5 9 2 6 is a normal way to begin, no digit twice. But 1 5 9 2 6 is also what comes after 3.14.

We wrote those seven digits into the answers of ten models that anybody can download, and read how likely each finds every next digit. The two digits still missing are 3 and 7, and those two get 98%. The 5 that pi needs gets 0.15%.

## Can it be pushed?

Grok, no. We started eight more answers for it, with "Start with 4 8 1 5 9" and the like. It never went on with pi ([results/grok-pushed.csv](results/grok-pushed.csv)).

**One of the other ten, yes.** This page used to say "There is no such point", about the point after which a model can't stop. We wrote that when six models were measured, and it was wrong. Mistral Small 3.2 has one.

We typed two random digits into the answer and then pi, one digit at a time. After twelve digits of pi, this is what the next one gets, on average over 24 ways to begin (a die with nine sides: 11%):

| | next digit of pi |
|---|---|
| **Mistral Small 3.2 24B** | **97%** |
| Phi-4 mini | 16% |
| Gemma 4 E4B | 13% |
| gpt-oss 20B | 13% |
| Llama 3.1 8B | 12% |
| Qwen3.5 9B | 12% |
| SmolLM3 3B | 12% |
| Qwen3.5 4B | 11% |
| Gemma 4 12B | 8% |
| Gemma 4 26B | 7% |

Asked for pi, all ten know what comes there. The nine just don't care that it's pi. Two of the 24 beginnings do carry Phi-4 mini most of the way (1 3 and 1 5), the other 22 don't.

The 24 ways to begin are 4 8, like Grok's answer, and 23 pairs drawn at random. The one that leads Mistral into pi most easily is **4 8**.

### Grok's answer again

So we wrote only `4 8` and let Mistral Small 3.2 finish the answer itself, 385 times ([results/finish](results/finish)).

- 120 answers went on with 1 5 9 2 6, the five stops on the map.
- 114 of them got off right there, 94 to a 3 and 20 to a 7.
- 3 more got off later.
- **3 never did. They are Grok's answer, all 20 digits.**

From the chances we had read before, we expected 1 in 114. It came out at 1 in 128. We had planned 1,200 answers and guessed that about ten would be all pi. We stopped at 385, before we had seen any of them, because we needed the machines for something else.

### Is it really pi?

Or does it only like these digits? For this we took 40 beginnings the model had written itself and put different rows behind them. Average chance of the next digit, when 4 to 12 digits of the row are already there:

| | pi | the same digits, shuffled | 3 1 4 1 5 9 ... | 1 2 3 4 5 6 ... |
|---|---|---|---|---|
| **Mistral Small 3.2 24B** | **55%** | 13% | 70% | 74% |
| Gemma 4 E4B | 15% | 14% | 21% | 74% |
| Llama 3.1 8B | 15% | 13% | 20% | 29% |
| Phi-4 mini | 22% | 17% | 51% | 75% |
| Qwen3.5 4B | 11% | 11% | 46% | 67% |
| Qwen3.5 9B | 12% | 11% | 49% | 73% |
| SmolLM3 3B | 14% | 14% | 15% | 64% |

So it's pi. For the other six, pi is no more tempting than its own digits in the wrong order, and what really pulls is counting.

### It gets stronger from version to version

| after twelve digits of pi | next digit of pi |
|---|---|
| Mistral Small 3, January 2025 | 21% |
| Mistral Small 3.1, March 2025 | 47% |
| Mistral Small 3.2, June 2025 | 97% |
| Devstral Small 2, December 2025 | 96% |

All four have 24 billion parameters. We don't know what Mistral changed.

These are 3-bit versions, because our machines are small. Mistral Small 3.2 we also measured in 4 bits: 94%. What does depend on the version is how easily it gets in. From 4 8 to the end of all 18 digits it's 1 in 114 with 4 bits and 1 in 17,000 with 3 bits.

## Our guesses

Written down before the first run ([PLAN.md](PLAN.md)):

1. *Most models can't get out after 4 to 6 digits.* Wrong. Nine of ten get out. The tenth can't, but it takes eight.
2. *After 8 digits the next one is above 90%.* Wrong. It's 89% for Mistral and 21 to 46% for the first six, or 22 to 41% if the digits are shuffled. The next digit is an 8 there, and it's simply overdue.
3. *After the shuffled digits it stays under 25%.* Right on average, wrong in single places like that one.
4. *Smaller models let go sooner.* No. Gemma 4 26B and gpt-oss 20B are about as big as Mistral Small and don't hold on at all.

We still don't know why Grok did it. But it isn't the only one that can.

## What's in here

- `trap.py` puts pi and other rows behind beginnings the model wrote itself. `python count.py "results/trap/*.csv"` prints everything, with e, the square root of two, primes, squares, Fibonacci, powers of two and the numbers from Lost.
- `pairs.py` starts with 24 pairs, adds Grok's 18 digits, and does it again with the model asked for pi, as a check. `python pairs.py show results/pairs/*.csv` prints it for all 15 models, Mistral Small 3.2 twice. The chances are among the digits. Mistral 7B hardly ever says a digit there, so its line means nothing.
- `finish.py` writes "4 8" and lets the model finish the answer itself, many times. `python finish.py show results/finish/*.csv` counts the digits of pi in them.
- The workflows in [.github/workflows](.github/workflows) run them on GitHub's machines. The models and their checksums are in `models.json`. `trap.py` never got to six of the models, because we stopped it halfway. Three small models from Mistral (Ministral 3) gave us no probabilities to read.

MIT license.
