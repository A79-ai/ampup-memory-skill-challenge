# For faculty

## Before the course

- **Get `practice_hidden.json` from AmpUp.** It holds the hidden families' practice runs. Put it in your own copy of this folder and
  don't share it with students.
- **Decide who provides the model key.** A practice score costs about $0.35 to $0.60. Give each team its own key with a spending limit.
- **Do a trial run** on a laptop like your students' own.

## Grade a team

Teams hand in only `memory.py`. From your own clean copy, with the three `LLM_` settings from the README:

```bash
python grade.py path/to/memory.py
```

It learns from the hidden families' practice runs, then sits their exam: 12 tasks, five tries each. One run varies by several points,
so run close results again.

## Suggested marks

| Part | Marks |
|---|---|
| Experiment log | 30 |
| Hidden exam score | 25 |
| Showing which change mattered | 20 |
| Viva | 15 |
| Report | 10 |

Beating 25% clearly shows that the memory works. Treat 40% as the stretch goal, since about 47% is the rough ceiling.

## What stops cheating, and what doesn't

| Risk | Protection |
|---|---|
| Editing the scorer or agent | You grade with your own copy |
| Reading tests, files or the key from `memory.py` | It runs in Docker with no network, no files and no key |
| The agent reading the tests | They're copied in only after it stops |
| Advice written by hand for known tasks | The hidden exam uses other families |
| Looking up the hidden tasks | **Not blocked.** The benchmark is public, so read the code for anything written for one task |
| Handing in code they don't understand | The viva: pick a failed task and ask for a change |

## Not tested yet

Setup and a memory search work on Ubuntu 24.04, on Intel and ARM. Full scoring runs have been done only on an Apple silicon Mac, and
nothing has been tried on Windows.
