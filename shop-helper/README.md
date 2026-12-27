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

**No key or payment card?** Use [kaggle.ipynb](kaggle.ipynb) instead. It runs on Kaggle's free GPU, with a smaller AI (Qwen3 14B). Make a
Kaggle account, verify your phone number, create a notebook, choose **File > Import Notebook** and follow the steps in it. You need
nothing else from this section, but compare your scores with [the free AI's table](#scores-with-the-free-ai).

To work on your own computer, you need Python 3.10 or newer, a Mac with an Apple chip (or Ubuntu 24.04), and [an OpenRouter key](../README.md#the-key-you-need).

```bash
cd shop-helper
./setup.sh && source .venv/bin/activate
export LLM_URL=https://openrouter.ai/api/v1
export LLM_KEY=paste-your-key-here
export LLM_MODEL=anthropic/claude-haiku-5.5
python score.py --no-memory      # the score to beat first
python score.py "starter"        # memory.py as it comes
```

A score takes under a minute and costs less than 10 cents. Then open `mistakes.md`: it shows each customer the AI got wrong, the
right answer, and what your memory told it. Change one thing in `memory.py` and score again. `experiments.csv` keeps every score.

## Scores to beat

| Version | Practice shops | Hidden shops |
|---|---|---|
| No memory | 15% | 12% |
| `memory.py` as it comes | 22% | 20% |
| Five answers an AI wrote from one prompt, average | 38% | 40% |
| The best of those five | 57% | 58% |
| The AI is told every rule | 88% | 86% |

These scores are with Claude Haiku 5.5.

### Scores with the free AI

The Kaggle notebook uses Qwen3 14B, which is weaker, so even a perfect memory scores lower.

| Version | Practice shops, on Kaggle | Practice shops, paid | Hidden shops, paid |
|---|---|---|---|
| No memory | 18% | 16% | 18% |
| `memory.py` as it comes | 31% | 31% | 29% |
| The best one-prompt answer from the table above | 34% | 46% | 34% |
| The AI is told every rule | 52% | 54% | 53% |

"Paid" is the same AI on OpenRouter. Kaggle runs a compressed copy of it. Both answer customers equally well, but the copy is worse at writing
rules, so code that uses `ask()` can score much lower there, as the third row shows.

**Code that suits one AI may not suit the other.** One of our own answers got 55% on the hidden shops with Claude, but only 14% on the
practice shops with Qwen. Pick one AI and stay with it.

You're graded on hidden shops, which have some kinds of rule you won't see in practice. Scores move by a few points from run to run,
so score a small gain again before you trust it.

## Rules

- Change only `memory.py`: Python's standard library, 2,500 characters at most, and at most 5 `ask()` calls a night.
- Don't write a practice shop's rules into your code. Hidden shops have other rules.
- You may use AI, but you'll have to explain your code.

## Stuck?

- **The AI ignores your note.** Read it as if you were the AI. "No receipt: MANAGER" made ours call the manager for people who
  never mentioned a receipt.
- **The note is missing.** Check that `recall()` looks for the same words `remember()` wrote.
- **Old rules win after day 4.** Put the day in each note, and trust the newest.
