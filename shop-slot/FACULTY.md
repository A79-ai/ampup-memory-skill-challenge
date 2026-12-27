# For faculty: shop memory

Students improve one file, `memory.py`, on 8 practice shops. You grade it on 12 hidden shops.

## Before the course

1. Follow [Set up](README.md#set-up) in your own copy, and install and start Docker. Keep this copy for grading.
2. Ask AmpUp for `hidden.json` and put it in this folder. Don't share it with students.
3. Check that grading works: `python grade.py memory.py` should give the starter about 41%.
4. Decide who pays for the AI. A practice score costs about 2 cents, so a key with a $3 limit gives a team over 100 tries.
   OpenRouter lets you make one key per team, each with its own limit. Teams can also practise for free with `kaggle.ipynb`, with no
   key. In our one test there, with an earlier version of the exercise, six answers scored within 2 points of the paid service, at about 4 minutes a score. You still need a key for grading, so that every team is graded on the same AI service.

## Grade a team

1. Collect their `memory.py` and `experiments.csv`.
2. Read the code for rules copied from the practice shops.
3. In your copy, run:

   ```bash
   source .venv/bin/activate
   export LLM_KEY=paste-your-key-here
   python grade.py path/to/memory.py
   ```

It takes one to four minutes, depending on how busy the AI service is, costs about 3 cents and prints a line such as `SCORE 72%`. The mistakes are saved next to the team's file as
`memory-mistakes.md`, so keep each team's file in its own folder.

Scores move a little between runs: three runs of our own code gave 71%, 72% and 74%. Treat teams within about 5 points of each other as
equal, because 240 customers is a small sample.

## Suggested marks

| Part | Marks |
|---|---|
| Experiment log: at least 12 tries, each with a reason | 30 |
| Hidden score | 25 |
| Showing which change made the difference | 20 |
| Viva: explain a mistake and fix it in front of you | 15 |
| Report | 10 |

**A high score alone doesn't show that a student did the work.** Of 43 answers an AI wrote from one prompt, the average was 47% but the
best reached 63%. Our own version, improved step by step, got 72%. That's why most of the marks are for the log, the explanation and
the viva.

A fair guide for the hidden score: about 41% is the starter, over 50% is a real improvement, over 63% beats every single prompt we
tried, and over 72% beats us.

## What stops cheating, and what doesn't

| Risk | Protection |
|---|---|
| Changing the scorer, the AI or its instructions | You grade with your own copy |
| Reading files, the hidden shops or the key | `memory.py` runs in Docker with no network, no other files and no key |
| Writing advice or answers for the AI | The scorer stops if a note isn't copied from that day's cases, or if `recall()` returns anything else |
| Reaching past `add`, `search` and `forget` | Their code only gets those three. The scorer holds the real memory |
| Code that never finishes | It's stopped after two minutes, and there's no score |
| Working out the answer in Python and showing the AI only notes that agree | **Allowed.** It has to be learned from the shop's own cases |
| Practice rules written into the code | They don't fit the hidden shops, but read the code anyway |
| Handing in code they don't understand | The viva |

## Not tested

Grading was run only on an Apple silicon Mac. Scoring was run there. An earlier version, where students
returned a list of notes instead of calling `memory.add()`, was also run on Kaggle; this one hasn't been. Your own Ubuntu or Windows computer hasn't been tried for this project.

If OpenRouter stops offering the model, change `MODEL` near the top of `score.py` for everyone, and expect different scores.
