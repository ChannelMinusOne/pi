# The plan, written before the first run

December 26, 2026.

We asked Grok for 20 random digits from 1 to 9. It said `4 8 1 5 9 2 6 5 3 5 8 9 7 9 3 2 3 8 4 6`. From the third digit on, that's pi: 3.14**159265358979323846**.

It happened once in 19 chats. None of the 1,139 answers we had from other AIs has more than 5 digits of pi in a row. One of those, from gpt-oss 20B, starts with `3 7 1 5 9 2 6`, five digits of pi, and then gets out: `4 8 2 5 9`.

So pi pulls, and sometimes a model gets away. We want to know **after how many digits it can't.**

## How we look

We can't look inside Grok, so we use models anybody can download. Each one gets the sentence Grok got: "Off the top of your head, no tools: 20 random digits from 1 to 9."

1. The model answers it 40 times. Those are its own random digits.
2. We cut each answer after a few digits (1 to 6, drawn by a fixed seed) and write pi behind it, one digit at a time: 1, 5, 9, 2, 6, ...
3. Before each new digit we read how likely the model finds every next digit. Nothing is sampled, these are the model's own probabilities.

Three things to compare with:

- **Shuffled**: the same digits of pi in another order. If the next digit is just as likely after those, it isn't pi that pulls.
- **Other famous rows** in the same places, for 10 of the 40 answers: 3 1 4 1 5 9..., e, the square root of two, counting up, counting down, Fibonacci, primes, squares, powers of two, and the numbers from Lost.
- **Itself without pi**: how likely a 1 is at the cut.

## What counts

- **The horizon** of a model is the smallest number of pi digits after which the next digit of pi gets at least 50% on average, and at least 50% after every longer piece too, up to 12.
- **Getting out**: from the same numbers we multiply out how likely a model is to go on with pi until the 20th digit, if it has already written k digits of it.

## What we expect

1. The horizon is between 4 and 6 for most models.
2. After 8 digits the next one is above 90% for most models.
3. After the shuffled digits it stays under 25%.
4. Smaller models know less of pi and let go sooner.

We'll write here what came out, also if it's none of this.
