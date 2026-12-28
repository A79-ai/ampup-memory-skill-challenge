# AmpUp Memory student projects

Small projects where you give an AI a memory and watch it learn from its mistakes. Each folder is one project, with its own set-up and
a score to beat. They all use [AmpUp Memory](https://github.com/A79-ai/ampup-memory).

| Project | What the AI does | Good to know |
|---|---|---|
| [shop-slot](shop-slot) | Answers a returns desk with one tiny memory slot, 100 tokens long | **Start here.** Better memory code clearly raises the score. About 4 minutes a score |
| [shop-helper](shop-helper) | Learns a shop's secret return rules from its manager | Harder. 3 to 5 minutes a score |

Both run in your browser on [Kaggle](https://www.kaggle.com)'s free GPU. **You don't need a key or a payment card**, just a Kaggle account with a verified phone number.

## How every project works

1. The AI tries some tasks and gets some wrong.
2. Your code saves what's worth remembering.
3. Before the next task, your code finds the notes that help.
4. The scorer tells you if the AI did better.

You only change `memory.py`. The AI, the tasks and the scorer stay the same for everyone.

## For faculty

Each project has a faculty guide: [shop-slot](shop-slot/FACULTY.md), [shop-helper](shop-helper/FACULTY.md). Grading runs on your computer with a key of your
own, and costs a few cents a team. The hidden tests aren't in this repo. Ask AmpUp for them.

## Help and feedback

If something in AmpUp Memory confused you or broke, open an [issue](https://github.com/A79-ai/ampup-memory/issues). It never affects
marks.

The code is under the [Apache License 2.0](LICENSE).
