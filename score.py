"""The fixed scorer. Don't change it.   python score.py "what I changed"   (or: python score.py --no-memory) """
import csv, glob, json, os, re, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from agent import HERE, instruction_of, ready, run
from frozen import Student, notes_from, remember

AREAS = {"E5": "Research", "E6": "Email and calendar"}
TRIES = {"dev": 2, "hidden": 5}  # how many times the agent does each task: 36 tries for practice, 60 hidden

def exam(split):
    """Tasks 4 to 6 of each family. Families 1 to 3 are the practice exam; faculty keep 4 and 5 for the hidden one."""
    names = {re.search(r"E\d-LS\d-T\d", open(f).read())[0]: os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(HERE, "tasks", "*", "task.toml"))}
    return [(i, names[i]) for i in sorted(names) if i[:2] in AREAS and i[-1] in "456" and (i[5] in "45") == (split == "hidden")] * TRIES[split]

def score(split, path, workers=6):
    memory = None
    if path:
        practice = json.load(open(os.path.join(HERE, f"practice_{split}.json")))
        with ThreadPoolExecutor(workers) as pool: notes = [n for made in pool.map(lambda r: notes_from(path, r), practice) for n in made]
        memory = remember(notes)
    def one(task):
        advice = ""
        if memory:
            advice = Student(path).call(memory, do="recall", instruction=instruction_of(task[1]))
        return {"id": task[0], "advice": advice, **run(task[1], advice)}
    try:
        with ThreadPoolExecutor(workers) as pool: return list(pool.map(one, exam(split)))
    finally:
        if memory: memory.close()

if __name__ == "__main__":
    args = sys.argv[1:]
    split = "hidden" if "--hidden" in args else "dev"
    path = None if "--no-memory" in args else os.environ.get("MEMORY_PY", "memory.py")
    change = " ".join(a for a in args if not a.startswith("--")) or ("no memory" if path is None else "no note")
    ready()
    started, results = time.time(), score(split, path)
    areas = defaultdict(list)
    for r in results: areas[AREAS[r["id"][:2]]].append(r["passed"])
    for area, passed in areas.items(): print(f"{area:22}{sum(passed):3} of {len(passed)}")
    total, cost = sum(r["passed"] for r in results), sum(r["cost"] for r in results)
    print(f"{'SCORE':22}{total:3} of {len(results)} = {100 * total / len(results):.0f}%   ({time.time() - started:.0f} s, ${cost:.2f})")
    json.dump([r for r in results if not r["passed"]], open("mistakes.json", "w"), indent=1)
    new = not os.path.exists("experiments.csv")
    with open("experiments.csv", "a", newline="") as f:
        if new: csv.writer(f).writerow(["when", "exam", "change", "passed", "of", *areas, "cost"])
        csv.writer(f).writerow([f"{datetime.now():%Y-%m-%d %H:%M}", split, change, total, len(results), *(sum(v) for v in areas.values()), round(cost, 3)])
    print("Failed tasks are in mistakes.json. Every run is logged in experiments.csv.")
