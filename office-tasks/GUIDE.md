# Student guide

## Your first hour

1. Follow [Set up](README.md#set-up), or open [kaggle.ipynb](kaggle.ipynb), and run `python score.py --no-memory`.
2. While it runs, read `memory.py` and one family in [TASKS.md](TASKS.md).
3. Run `python score.py "starter"`.
4. Look at what failed, as shown below.
5. Change one thing in `memory.py` and score it.

## Read the failures

Start with `mistakes.md`. It lists each failed task once, with the checks it failed and the start of the advice your code gave.

`mistakes.json` has the full record of every failed try, and it's large. To see what the agent did on one task:

```bash
python -c "
import json
print(next(m['transcript'] for m in json.load(open('mistakes.json')) if m['task'] == 'implicit-fact-check'))
"
```

Some checks have only a name, so work out the reason from what the agent did.

Then sort each failure into one of three groups:

| Group | How you can tell | Where to fix it |
|---|---|---|
| Never saved | No note holds the lesson | `make_notes()` |
| Not found | A note holds it, but the advice doesn't | `recall()` |
| Ignored | The advice says it, but the agent didn't do it | How the advice is worded |

Your saved notes are in `learned/`, one file per practice run.

## Improve one thing at a time

1. Count the three groups and pick the biggest.
2. Guess one cause and change one thing.
3. Score it with a note: `python score.py "one note per failed check"`.
4. Keep it or undo it. `experiments.csv` logs every try, including the bad ones.

**Repeat small gains.** Two runs of the same code can differ by several points. Run a version three times before you call it better.

## Week by week

Suggested for a course where agent memory starts in week 5.

| Week | Do | Hand in |
|---|---|---|
| 5 | Run the agent with no memory and with the starter | Both scores |
| 6 | Read every failed practice run | A table of why the agent fails |
| 7 and 8 | Improve `make_notes()`: what to save, how long, in whose words | Your log so far |
| 9 and 10 | Improve `recall()`: what to search for, what to drop, how to phrase advice | At least 12 logged tries |
| 11 | Remove your changes one by one, and run your best version three times | Which change mattered |
| 12 | Freeze the code | `memory.py` for the hidden exam |
| 13 to 15 | Write, take the viva and present | A four-page report |

## Using AI

You may. We measured what it does alone: ten one-prompt answers averaged 34% on the hidden exam, against
25% to 28% with no memory, and the best passed 40%. An AI that ran the scorer eight times and kept its best version also passed 40%.

The best one-prompt answers did it with general advice typed into `recall()`, and scored about the same with an empty memory. So check
what your memory adds: make `make_notes()` return an empty list, score again, and compare. In the viva you'll be asked to change your code
on the spot, so make sure you understand it.

If your result is strong, see [PAPER.md](PAPER.md).
