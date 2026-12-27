# Office tasks

An AI agent does office tasks: checking citations, comparing sources, sorting email, tracking action items. It has
practised on some, and its practice was graded. You write the memory that turns that practice into advice, so it
passes harder tasks it has never seen.

You change one file, `memory.py`:

- `make_notes()` reads one graded practice run and returns notes. [AmpUp Memory](https://github.com/A79-ai/ampup-memory)
  saves them.
- `recall()` searches those notes before each exam task and returns up to 4,000 characters of advice, about 1,000 tokens.

The tasks are the Research, and Email and calendar, areas of
[SkillEvolBench 2.0](https://github.com/A79-ai/skillevolbench-2.0).

## Example

In practice, the agent checks ten citations. The task wants a good citation labelled `valid`, but it labels one `partially_supported`,
so it fails. In the exam it gets a new list with invented citations mixed in, labels a good one `real`, and fails for much the same
reason. Your code reads the practice run, saves what's worth keeping, and tells the agent before the exam.

## Guides

| File | What's in it |
|---|---|
| [TASKS.md](TASKS.md) | The 36 practice and exam tasks, and how the hidden exam differs |
| [GUIDE.md](GUIDE.md) | Your first hour, reading failures, a weekly plan |
| [PAPER.md](PAPER.md) | What a workshop paper would need |
| [FACULTY.md](FACULTY.md) | Grading, marks, and what stops cheating |

## Set up

**No key, no Docker, or on Windows?** Use [kaggle.ipynb](kaggle.ipynb). It runs on Kaggle's free GPUs with a smaller AI (Qwen3.5 9B), and walks
you through each step. A score takes about 15 to 25 minutes. You need nothing else from this section, but compare your scores with
[the free AI's table](#scores-with-the-free-ai).

To work on your own computer, you need [an OpenRouter key](../README.md#the-key-you-need), Docker running, Python 3 with `venv`, and an Apple silicon Mac or Linux with Ubuntu 24.04 or newer (on Windows, WSL with Ubuntu 24.04).

```bash
cd office-tasks
./setup.sh && source .venv/bin/activate
export LLM_URL=https://openrouter.ai/api/v1 LLM_KEY=your-key LLM_MODEL=anthropic/claude-haiku-5.5
python score.py --no-memory      # the score to beat first
python score.py "starter"        # memory.py as it comes
```

A run takes about 5 to 10 minutes and costs about $0.35 to $0.60. It prints a line as each try finishes. Afterwards, read
`mistakes.md` for why tasks failed, and `mistakes.json` for everything the agent did. Every run is logged in `experiments.csv`.

## Scores to beat

Hidden exam, Claude Haiku 5.5, December 2026: 12 tasks, five tries each.

| Version | Passes |
|---|---|
| No memory, three runs | 25% to 28% |
| `memory.py` as it comes | 25% |
| Ten `memory.py` files an AI wrote from one prompt each, average | 34% |
| The best of those ten | 40% |
| `memory.py` an AI improved over eight scored tries | 40% |

**A high score doesn't prove the memory works.** The best one-prompt files typed general advice into `recall()`, such as "read every
file first". With their memory emptied, they still scored 38% to 43%. Always score your code with an empty memory too, and report both.

An agent told exactly which checks it had failed passed 47% (three tries per task), so treat that as a rough ceiling.
You only see the practice exam, where no memory and the starter pass 17% to 28%. Scores move by several points from run to
run, so repeat a small gain before you trust it.

### Scores with the free AI

The Kaggle notebook uses Qwen3.5 9B. It passes fewer tasks than Claude. Each cell shows tasks passed, then the share of small
checks passed.

| Version | Practice, on Kaggle | Practice, paid | Hidden exam, paid |
|---|---|---|---|
| No memory | 11%, 73% | 11%, 73% | 8%, 78% |
| `memory.py` as it comes | 17%, 78% | 19%, 75% | 8%, 75% |
| One of the one-prompt answers above | 39%, 85% | 25% to 28%, 83% | 15%, 84% |
| The same answer with its memory emptied | not run | 28%, 81% | not run |

"Paid" is the same AI on OpenRouter. Kaggle tries each practice task once, and the paid practice exam tries it twice. Files that nobody
has touched already pass 56% of the practice checks, so treat that as zero.

As with Claude, that answer's gain comes from general advice typed into the code, not from its memory. Nobody has yet shown a clear gain
from memory alone here, so that's the thing to beat.

## Rules

- Work in teams of two or three. You may use AI.
- Change only `memory.py`: Python's standard library, under 20 KB, at most 5 `ask()` calls per practice run.
- Write nothing for a single task or family. The hidden exam uses families you haven't seen.
- Don't read the tests in `tasks/`.

## Help and feedback

Something in AmpUp Memory confused you or broke? Open an [issue](https://github.com/A79-ai/ampup-memory/issues) or start a
[discussion](https://github.com/A79-ai/ampup-memory/discussions). It never affects marks.

## Credits

The tasks come from [SkillEvolBench](https://github.com/AIoT-MLSys-Lab/SkillEvolBench) (Lei et al., 2026,
[paper](https://arxiv.org/abs/2605.24117)), with the corrected tests of
[SkillEvolBench 2.0](https://github.com/A79-ai/skillevolbench-2.0). `setup.sh` downloads them.

The code here is under the [Apache License 2.0](../LICENSE). That doesn't cover the benchmark's own text, which `practice_dev.json`
quotes.
