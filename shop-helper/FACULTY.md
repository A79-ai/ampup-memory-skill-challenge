# For faculty: shop helper

1. Follow [Set up](README.md#set-up) in your own copy, and start Docker.
2. Ask AmpUp for `hidden.json` and put it in this folder. Don't share it with students.
3. Collect each team's `memory.py` and read it for rules copied from the practice shops.
4. Run `python grade.py path/to/memory.py`. It opens 12 hidden shops and prints a score in about two minutes. Student code runs in Docker with no
   network, no files and no key.
5. Grade each team twice and use the average. Save a copy of `mistakes.md` each time, as the next run replaces it.

No memory scores 12% on the hidden shops, and an AI told every rule scores 86%.

**If your students use the free Kaggle notebook,** tell every team to, and grade them on the same AI: set
`LLM_MODEL=qwen/qwen3-14b` before step 4. Code that suits one AI may not suit the other. With this one, no memory scores 18% on the hidden
shops, the starter 29%, and an AI told every rule 53%. You still need a key for grading. Code that uses `ask()` can score about 12 points lower on
Kaggle than it does with a key, so tell students not to compare the two.

**Know this before you set it.** One good AI prompt can reach 58%, and we improved a memory by hand over seven versions and got 55%.
So a high score alone doesn't show that a student did the work. Ask them to explain a mistake and fix it in front of you.
