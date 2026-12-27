# For faculty

You set this up once, teams work on their own laptops or on Kaggle for about seven weeks, and then you grade one file per team.

There are two exams. Students score themselves on the **practice exam** as often as they like. You grade on the **hidden exam**, which
uses kinds of task they haven't seen, so it shows whether their memory works on something new.

## 1. Before the course (about an hour)

1. Follow [Set up](README.md#set-up), as a student would. Keep this copy for grading.
2. Ask AmpUp for `practice_hidden.json` and put it in that folder. Don't share it with students.
3. Check that grading works by running `python grade.py memory.py` on the starter file. We got 25%.
4. Decide who pays for model calls, and give each team its own key with a spending limit. A practice score costs about $0.35 to $0.60,
   so $15 covers at least 25 of them.

**If your students use the free Kaggle notebook,** they need no key, but you still need one for grading. Grade them on the same AI by setting
`LLM_MODEL=qwen/qwen3.5-9b`. It costs about $1 a run. On the hidden exam it separates teams less than Claude does: no memory and the
starter both pass 8%, and the good one-prompt answer we tried passes 15%. So compare `Checks passed` as well, and lean on the log and the viva. That answer
scored the same on the practice exam with its memory emptied, so ask teams for their empty-memory score here too.

## 2. During the course (weeks 5 to 11)

Students work from [GUIDE.md](GUIDE.md). You collect:

| Week | What each team hands in |
|---|---|
| 5 | Two practice scores: no memory and the starter |
| 6 | A table of why the agent fails |
| 10 | `experiments.csv`, with at least 12 tries |
| 11 | Which of their changes made the difference |

## 3. Grade the hidden exam (week 12)

1. Collect each team's `memory.py`. You need nothing else from them.
2. Read it for anything written for one specific task.
3. In your grading copy, set the three `LLM_` values from the README, then run:

   ```bash
   python grade.py path/to/memory.py
   ```

It learns from the hidden practice runs, then sits 12 tasks five times each, and prints a score such as `24 of 60 = 40%`. Allow about 10
minutes and $1 per run. Scores vary, so grade each team twice and use the average.

The next run overwrites `mistakes.md`, which lists the failures. Save a copy for each team, as you'll need it for the viva.

## 4. Final marks (weeks 13 to 15)

In the viva, pick a failed task and ask the team to change their code to fix it. Use the copy of `mistakes.md` you saved.

| Part | Suggested marks |
|---|---|
| Experiment log | 30 |
| Hidden exam score | 25 |
| Showing which change mattered | 20 |
| Viva | 15 |
| Report | 10 |

No memory scores 25% to 28%. A single AI prompt averages 34% and can reach 40%, mostly by typing general advice into `recall()`, so a high
score alone doesn't show the memory works. Ask each team for their score with an empty memory too, and give credit for the difference.
About 47% is the rough ceiling.

## What stops cheating, and what doesn't

| Risk | Protection |
|---|---|
| Editing the scorer or agent | You grade with your own copy |
| Reading tests, files or the key from `memory.py` | It runs in Docker with no network, no files and no key |
| The agent reading the tests | They're copied in only after it stops |
| Advice written by hand for known tasks | The hidden exam uses other kinds of task |
| General advice typed into `recall()` | **Not blocked.** It scored 38% to 43% with an empty memory, so compare the two scores |
| Looking up the hidden tasks | **Not blocked.** The benchmark is public, which is why you read the code |
| Handing in code they don't understand | The viva |

## Not tested yet

Setup and a memory search work on Ubuntu 24.04, on Intel and ARM. Full scoring runs have been done only on an Apple silicon Mac, and
nothing has been tried on Windows. On Kaggle we ran three full scores, and every task's tests gave the same
results as in Docker.
