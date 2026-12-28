# Shop helper

An AI starts work at a shop's returns desk, and nobody tells it the rules. It gets things wrong, and every night the manager
explains the right answers. You write the memory that helps it do better the next day.

> **Monday.** "I'd like to return this jacket. I got it 26 days ago." The AI says REFUND.
> **Monday night.** The manager says: "REFUSE. We never take back clothes."
> **Tuesday.** Somebody brings back jeans. Does your AI remember?

Each shop is open for six days, with ten customers a day. Every shop has its own rules, and on day 4 some of them change without
warning. Your score is how many customers the AI gets right on days 5 and 6.

## Your job

Change one file, `memory.py`. It has two functions:

- `remember()` runs every night. It sees the day's customers and what the manager said, and returns notes.
  [AmpUp Memory](https://github.com/A79-ai/ampup-memory) saves them.
- `recall()` runs before each customer. It searches those notes and gives the AI up to 200 characters to read.

## Set up

Everything runs in your browser on Kaggle's free GPU. You don't need a key, a payment card or a powerful computer.

1. Download [kaggle.ipynb](kaggle.ipynb).
2. Make a [Kaggle](https://www.kaggle.com) account and verify your phone number. Kaggle asks for this before it lends you a GPU.
3. Create a notebook, choose **File > Import Notebook** and pick the file. If Kaggle says your settings have changed, choose **OK**.
4. Follow the steps in the notebook, from top to bottom.

Kaggle runs one GPU notebook at a time, so stop any other session first. It can take a while to find you a free GPU, and the set-up step then takes 5 to 10 minutes. After that, a score takes 3 to 5 minutes.

After each score, open `mistakes.md`. It shows each customer the AI got wrong, the right answer, and what your memory told it. Change one
thing in `memory.py` and score again. `experiments.csv` keeps every score. Download both files before you leave, because Kaggle may clear them.

## Scores to beat

| Version | Practice shops, on Kaggle | Hidden shops |
|---|---|---|
| No memory | 18% | 18% |
| `memory.py` as it comes | 31% | 29% |
| The best answer we tried on this AI | 34% | 34% |
| The AI is told every rule | 52% | 53% |

**This one is hard.** The AI is small, so even with every rule in front of it, it's right only about half the time. Try [shop-slot](../shop-slot)
first. Our best answer here came from a single AI prompt, so there's plenty of room to beat us.

The AI isn't good at writing rules. Check what `ask()` gives you before you save it.

You're graded on hidden shops, which have some kinds of rule you won't see in practice. Your teacher runs that part. Scores move by a few points
from run to run, so score a small gain again before you trust it.

## Rules

- Change only `memory.py`: Python's standard library, 2,500 characters at most, and at most 5 `ask()` calls a night.
- Don't write a practice shop's rules into your code. Hidden shops have other rules.
- You may use AI, but you'll have to explain your code.

## Stuck?

- **The AI ignores your note.** Read it as if you were the AI. "No receipt: MANAGER" made ours call the manager for people who
  never mentioned a receipt.
- **The note is missing.** Check that `recall()` looks for the same words `remember()` wrote.
- **Old rules win after day 4.** Put the day in each note, and trust the newest.
