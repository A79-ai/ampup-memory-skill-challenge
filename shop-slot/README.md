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

You use [AmpUp Memory](https://github.com/A79-ai/ampup-memory), which saves notes and finds them again. Your code gets the shop's own
`memory`, and you decide what goes in, what comes out and what to forget:

```python
id = memory.add(text)                 # save a note
notes = memory.search("jacket", k=5)  # up to 5 notes, best match first: {"id", "text", "score", "day"}
memory.forget(id)                     # delete a note
```

Change one file, `memory.py`. It has two functions:

- `remember(memory, day, cases)` runs every night. It sees the day's ten cases and adds the pieces worth keeping. It can also search
  for old notes and forget them.
- `recall(memory, day, customer)` runs before each customer. It searches the notes and returns the text of the useful ones, most
  important first. Notes go into the slot until it's full.

Your code starts fresh every time it's called, so variables are lost. `memory` is the only thing that lasts from one day to the next.

## Set up

Everything runs in your browser on Kaggle's free GPU. You don't need a key, a payment card or a powerful computer.

1. Download [kaggle.ipynb](kaggle.ipynb).
2. Make a [Kaggle](https://www.kaggle.com) account and verify your phone number. Kaggle asks for this before it lends you a GPU.
3. Create a notebook, choose **File > Import Notebook** and pick the file. If Kaggle says your settings have changed, choose **OK**.
4. Follow the steps in the notebook, from top to bottom.

Kaggle runs one GPU notebook at a time, so stop any other session first. It can take a while to find you a free GPU, and the set-up step then takes 5 to 10 minutes. After that, a score takes about 4 minutes.

The notebook starts with a warm-up where you add, search and forget notes yourself. In the exercise, `memory` works the same way, with two
differences: the scorer checks every note, and each search result also has the `day` the note was last saved.

## Improve your score

1. Open `mistakes.md`. It shows each customer the AI got wrong, the right answer, and what was in the memory slot.
2. Ask why. Was the right case never saved, not found, pushed out by worse notes, or there but ignored?
3. Change one thing in the `memory.py` cell and run it.
4. Score again, with a few words on what you changed: `!python score.py "newest notes first"`.

`experiments.csv` keeps every score. Download it with your `memory.py` before you leave, because Kaggle may clear both. You hand in the two files.

## Scores to beat

| Version | Practice shops, on Kaggle | Hidden shops |
|---|---|---|
| No memory | 18% | 21% |
| `memory.py` as it comes | 43% | 41% |
| 43 answers an AI wrote from one prompt, average | | 47% |
| The best of those 43 | 54% | 63% |
| Our own best, improved step by step | 76% | 72% |
| Notes picked by someone who knows the right answer | 86% | 88% |

You're graded on hidden shops, which have some kinds of rule you won't see in practice. Your teacher runs that part.

Try `!python score.py --told-the-rules` too. It hands the AI the shop's whole rulebook and still gets only about half right. A few well-chosen memories
beat it.

The same code can score a few points higher or lower when you run it again, because AmpUp Memory may put notes that match about as well in
a different order. Score a small improvement twice before you trust it.

## Rules

- Change only `memory.py`. Use Python's standard library, and 2,500 characters at most.
- Notes must be copied from that day's cases. `recall()` can only search, and must return notes that are in memory. The scorer stops if
  you break either rule.
- Don't write a practice shop's rules into your code. Hidden shops have other rules.
- You may use AI to help you write code, but you'll have to explain it.

## Stuck?

- **The right note is missing from the slot.** Print what `memory.search()` returns. It finds similar words, so jeans may not find a jacket.
- **The slot fills up too soon.** You can save part of a case instead of all of it.
- **Old rules win after day 4.** Each note comes with its day, so you can trust the newest or forget the old one. Forgetting alone won't save you:
  added to three of our versions, it changed scores by 4 points at most, sometimes for the worse.
- **The notes disagree.** The AI often follows the wrong one. Show it only the notes that point the same way.

If something in AmpUp Memory confused you or broke, open an [issue](https://github.com/A79-ai/ampup-memory/issues). It never affects
marks.
