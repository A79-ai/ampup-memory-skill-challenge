# Skill challenge

An AI agent does office tasks: checking citations, comparing sources, sorting email, tracking action items. It has
practised on some, and its practice was graded. You write the memory that turns that practice into advice, so it
passes harder tasks it has never seen.

You change one file, `memory.py`:

- `make_notes()` reads one graded practice run and returns notes. [AmpUp Memory](https://github.com/A79-ai/ampup-memory)
  saves them.
- `recall()` searches those notes before each exam task and returns up to 4,000 characters of advice, about 1,000 tokens.

The tasks are the Research, and Email and calendar, areas of
[SkillEvolBench 2.0](https://github.com/A79-ai/skillevolbench-2.0).

## Set up

You need Docker running, Python 3 with `venv`, and an Apple silicon Mac or Linux with Ubuntu 24.04 or newer (on Windows, WSL with Ubuntu 24.04).

```bash
./setup.sh && source .venv/bin/activate
export LLM_URL=https://openrouter.ai/api/v1 LLM_KEY=your-key LLM_MODEL=anthropic/claude-haiku-5.5
python score.py --no-memory      # the score to beat first
python score.py "starter"        # memory.py as it comes
```

A run takes about 5 to 10 minutes and costs about $0.35 to $0.60. Failed tasks go to `mistakes.json`, with what the agent did and
which checks it failed. Every run is logged in `experiments.csv`.

## Scores to beat

Hidden exam, Claude Haiku 5.5, December 2026: 12 tasks, five tries each, one run per row.

| Version | Passes |
|---|---|
| No memory | 25% |
| `memory.py` as it comes | 25% |
| Best of three `memory.py` files an AI wrote from one prompt | 25% |
| `memory.py` an AI improved over eight scored tries | 40% |

An agent told exactly which checks it had failed passed 47% (three tries per task), so treat that as a rough ceiling.
You only see the practice exam, where no memory and the starter also pass about 25%. Scores move by several points from run to
run, so repeat a small gain before you trust it.

## Rules

- Change only `memory.py`: Python's standard library, under 20 KB, at most 5 `ask()` calls per practice run.
- Write nothing for a single task or family. The hidden exam uses families you haven't seen.
- Don't read the tests in `tasks/`.

## For faculty

Teams hand in only `memory.py`. Grade it from your own clean copy, with `practice_hidden.json` added. That file holds the hidden
families' practice runs and isn't in this repository, so ask AmpUp for it.

```bash
python grade.py path/to/memory.py
```

It learns from the hidden families' practice, then sits their exam: 12 tasks, five tries each. Student code runs with no network, no
files and no key, and the agent can't see the tests while it works. The benchmark is public, so read the code too.

## Help and feedback

Something in AmpUp Memory confused you or broke? Open an [issue](https://github.com/A79-ai/ampup-memory/issues) or start a
[discussion](https://github.com/A79-ai/ampup-memory/discussions). It never affects marks.

## Credits

The tasks come from [SkillEvolBench](https://github.com/AIoT-MLSys-Lab/SkillEvolBench) (Lei et al., 2026,
[paper](https://arxiv.org/abs/2605.24117)), with the corrected tests of
[SkillEvolBench 2.0](https://github.com/A79-ai/skillevolbench-2.0). `setup.sh` downloads them.

The code here is under the [Apache License 2.0](LICENSE). That doesn't cover the benchmark's own text, which `practice_dev.json`
quotes.
