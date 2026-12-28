# For faculty: shop helper

Students practise for free with `kaggle.ipynb`. They need a Kaggle account with a verified phone number, and no key. Only you need a key, for grading.

## Before the course

1. Get a copy of this folder for grading, on a Mac with an Apple chip or Ubuntu 24.04. You need Python 3.10 or newer, and Docker running.
2. Ask AmpUp for `hidden.json` and put it in this folder. Don't share it with students.
3. Get a key from [OpenRouter](https://openrouter.ai) and give it a spending limit.
4. Check that grading works. The starter should get about 29%:

   ```bash
   ./setup.sh && source .venv/bin/activate
   export LLM_URL=https://openrouter.ai/api/v1
   export LLM_KEY=paste-your-key-here
   export LLM_MODEL=qwen/qwen3-14b
   python grade.py memory.py
   ```

Always grade with `qwen/qwen3-14b`, the AI students practise on. Code that suits one AI may not suit another: one of our answers got 55% on the
hidden shops with Claude Haiku 5.5, but only 14% on the practice shops with this one.

## Grade a team

1. Collect their `memory.py` and `experiments.csv`, and read the code for rules copied from the practice shops.
2. Run `python grade.py path/to/memory.py`. It opens 12 hidden shops and prints a score in about two minutes. Student code runs in Docker with no
   network, no files and no key.
3. Grade each team twice and use the average. Save a copy of `mistakes.md` each time, as the next run replaces it.

On the hidden shops, no memory scores 18%, the starter 29%, the best answer we tried 34%, and an AI told every rule 53%.

**Know this before you set it.** There's less room to improve here than in [shop-slot](../shop-slot/FACULTY.md), so start with that one. Code that uses
`ask()` can score about 12 points higher in grading than on Kaggle, because Kaggle runs a compressed copy of the AI that is worse at writing rules.
A high score alone doesn't show that a student did the work, so ask them to explain a mistake and fix it in front of you.

Grading was run only on an Apple silicon Mac. No student has tried this project yet.
