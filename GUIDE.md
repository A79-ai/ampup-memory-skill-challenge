# Student guide

## Your first hour

1. Follow [Set up](README.md#set-up) and run `python score.py --no-memory`. **It prints nothing for about 4 minutes.** That's normal.
2. While it runs, read `memory.py` and one family in [TASKS.md](TASKS.md).
3. Run `python score.py "starter"`.
4. Look at what failed, as shown below.
5. Change one thing in `memory.py` and score it.

## Read the failures

`mistakes.json` holds every failed try and is large, so print a summary first:

```bash
python -c "
import json
for m in json.load(open('mistakes.json')):
    print(m['id'], m['task'])
    for c in m['checks']:
        if not c['passed']: print('   ', c['check'], '-', c['message'][:120] or 'no message')
"
```

Each entry also has `advice` (what your code told the agent) and `transcript` (what the agent did). Some checks have a name and no
message, so work out the reason from the transcript.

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

You may. We measured what it does alone: the best of three one-prompt answers passed 25% of the hidden exam, the same as no
memory. An AI that ran the scorer eight times and kept its best version passed 40%. In the viva you'll be asked to change your code
on the spot, so make sure you understand it.

If your result is strong, see [PAPER.md](PAPER.md).
