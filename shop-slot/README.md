# Shop memory

A small AI starts work at a shop's returns desk. Nobody tells it the rules, so it gets most customers wrong. Every night the manager
explains the right answers. You choose what it remembers.

> **Monday.** "I'd like to return this jacket. I got it 26 days ago." The AI says REFUND.
> **Monday night.** The manager says: "Right answer: REFUSE. We never take back clothes."
> **Tuesday.** Somebody brings back jeans. Does the AI see the right memory?

Each shop is open for six days, with ten customers a day. Every shop has its own rules, and on day 4 some of them change without
warning. Your score is how many customers the AI gets right on days 5 and 6.

## What makes it hard

The AI and its instructions are the same for everyone. The only thing you control is a small memory slot: **100 tokens** for each
customer. A word, a number or a punctuation mark counts as one token, so that's room for two or three old cases.

You can't write advice for the AI either. Every note must be copied, word for word, from something that happened in the shop that day.
Your job is to save the right pieces and pick the best few for each customer.

## Your job

Change one file, `memory.py`. It has two functions:

- `remember()` runs every night. It sees the day's ten cases and returns the pieces worth saving.
  [AmpUp Memory](https://github.com/A79-ai/ampup-memory) stores them.
- `recall()` runs before each customer. It searches the saved notes and returns them in order, most important first. Notes go into
  the slot until it's full.

## Set up

**No key or payment card?** Use [kaggle.ipynb](kaggle.ipynb) instead, which runs the same AI on Kaggle's free GPU. Make a Kaggle account,
verify your phone number, create a notebook, choose **File > Import Notebook** and follow the steps in it. A score takes
about 4 minutes. In our test, scores there were within 2 points of the paid service. You need nothing else from this section.

To work on your own computer, you need Python 3.10 or newer, and a Mac with an Apple chip or Ubuntu 24.04.

You also need a key from [OpenRouter](https://openrouter.ai), which runs the AI (Qwen3 14B). If you're on a course, ask your teacher
first, as they may give you one. AmpUp Memory runs on your own computer, so it needs no key and no account.

```bash
./setup.sh && source .venv/bin/activate
export LLM_KEY=paste-your-key-here
python score.py --no-memory      # the score to beat first
python score.py "starter"        # memory.py as it comes
```

A score usually takes under a minute, or a few minutes when the AI service is busy, and costs about 2 cents. Never put your key in a file you share.

## Improve your score

1. Open `mistakes.md`. It shows each customer the AI got wrong, the right answer, and what was in the memory slot.
2. Ask why. Was the right case never saved, not found, pushed out by worse notes, or there but ignored?
3. Change one thing in `memory.py`.
4. Score again, with a few words on what you changed: `python score.py "newest notes first"`.

`experiments.csv` keeps every score. Hand it in with your code.

## Scores to beat

| Version | Practice shops | Hidden shops |
|---|---|---|
| No memory | 16% | 21% |
| `memory.py` as it comes | 43% | 41% |
| 25 answers an AI wrote from one prompt, average | | 47% |
| The best of those 25 | 56% | 63% |
| Our own best, improved step by step | 78% | 72% |
| Notes picked by someone who knows the right answer | 88% | 88% |

You're graded on hidden shops, which have some kinds of rule you won't see in practice.

Try `python score.py --told-the-rules` too. It hands the AI the shop's whole rulebook and still gets only about half right. A few well-chosen memories
beat it.

## Rules

- Change only `memory.py`. Use Python's standard library, and 2,500 characters at most.
- Notes must be copied from that day's cases, and `recall()` can only return saved notes. The scorer stops if they aren't.
- Don't write a practice shop's rules into your code. Hidden shops have other rules.
- You may use AI to help you write code, but you'll have to explain it.

## Stuck?

- **The right note is missing from the slot.** Print what `search()` returns. It finds similar words, so jeans may not find a jacket.
- **The slot fills up too soon.** You can save part of a case instead of all of it.
- **Old rules win after day 4.** Each note comes with its day. Trust the newest.
- **The notes disagree.** The AI often follows the wrong one. Show it only the notes that point the same way.

If something in AmpUp Memory confused you or broke, open an [issue](https://github.com/A79-ai/ampup-memory/issues). It never affects
marks.
