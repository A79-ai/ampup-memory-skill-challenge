# AmpUp Memory student projects

Small projects where you give an AI a memory and watch it learn from its mistakes. Each folder is one project, with its own set-up and
a score to beat. They all use [AmpUp Memory](https://github.com/A79-ai/ampup-memory).

| Project | What the AI does | You need | One score takes |
|---|---|---|---|
| [shop-slot](shop-slot) | Answers a returns desk with one tiny memory slot, 100 tokens long | Python, or just a free Kaggle account | Under a minute and 2 cents, or 4 minutes free on Kaggle |
| [shop-helper](shop-helper) | Learns a shop's secret return rules from its manager | Python, or just a free Kaggle account | Under a minute, under 10 cents, or 3 to 5 minutes free on Kaggle |
| [office-tasks](office-tasks) | Checks citations, compares sources and sorts email, then sits a harder exam | Python and Docker, or just a free Kaggle account | 5 to 10 minutes and 35 to 60 cents, or about 15 to 25 minutes free on Kaggle |

**New here? Start with [shop-slot](shop-slot).** You can run it free, with no key.

## How every project works

1. The AI tries some tasks and gets some wrong.
2. Your code saves what's worth remembering.
3. Before the next task, your code finds the notes that help.
4. The scorer tells you if the AI did better.

You only change `memory.py`. The AI, the tasks and the scorer stay the same for everyone.

## The key you need

Every project has a free Kaggle notebook that needs no key. To work on your own computer, you need one key, from
[OpenRouter](https://openrouter.ai). It pays for the AI: Qwen3 14B in shop-slot, Claude Haiku 5.5 in the other two. If you're on a course, ask your
teacher first, as they may give you one.

1. Sign in to OpenRouter and add a little credit.
2. Create an API key and give it a spending limit.
3. Paste it on the `LLM_KEY` line when you follow a project's set-up.

AmpUp Memory runs on your own computer, so it needs no key and no account. Never put your key in a file you share or commit.

## For faculty

Each project has a faculty guide: [shop-slot](shop-slot/FACULTY.md), [shop-helper](shop-helper/FACULTY.md), [office-tasks](office-tasks/FACULTY.md). The hidden tests
aren't in this repo. Ask AmpUp for them.

## Help and feedback

If something in AmpUp Memory confused you or broke, open an [issue](https://github.com/A79-ai/ampup-memory/issues). It never affects
marks.

The code is under the [Apache License 2.0](LICENSE).
