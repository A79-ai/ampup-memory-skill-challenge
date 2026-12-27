"""The fixed scorer. Don't change it.   python score.py "what I changed"   (or: python score.py --no-memory) """
import csv, glob, json, os, re, sys, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from agent import LOCAL, instruction_of, run
from box import HERE, ready
from frozen import Student, notes_from, remember

AREAS = {"E5": "Research", "E6": "Email and calendar"}
TRIES = {"dev": 1 if LOCAL else 2, "hidden": 5}  # how many times the agent does each task: 36 tries for practice (18 on Kaggle, which is slower), 60 hidden

def exam(split):
    """Tasks 4 to 6 of each family. Families 1 to 3 are the practice exam; faculty keep 4 and 5 for the hidden one."""
    names = {re.search(r"E\d-LS\d-T\d", open(f).read())[0]: os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(HERE, "tasks", "*", "task.toml"))}
    return [(i, names[i]) for i in sorted(names) if i[:2] in AREAS and i[-1] in "456" and (i[5] in "45") == (split == "hidden")] * TRIES[split]

def summary(results):
    """The failures in short: each task once, with the checks it failed and the advice it got."""
    tries, out = defaultdict(list), ["# Failed tasks", "", "What the agent did is in mistakes.json, under the same task name."]
    for r in results: tries[r["task"]].append(r)
    for task, rs in tries.items():
        failed = [r for r in rs if not r["passed"]]
        if not failed: continue
        out += ["", f"## {task}: failed {len(failed)} of {len(rs)} tries", ""]
        checks = {c["check"]: c["message"] for r in failed for c in r["checks"] if not c["passed"]}
        for check, message in checks.items():
            words = check.split(".")[-1].removeprefix("test_").replace("_", " ")
            out.append(f"- {words}" + (f": {' '.join(message.split())[:200]}" if message else ""))
        if not checks: out.append("- the tests gave no result")
        advice = " ".join(failed[0]["advice"].split())
        out += ["", "Advice it got: " + (advice[:300] + ("..." if len(advice) > 300 else "") or "none")]
    return "\n".join(out) + "\n"

def score(split, path, workers=8 if LOCAL else 6):
    memory, tasks, done = None, exam(split), []
    if not tasks: raise SystemExit("No tasks found. Delete the tasks folder and run ./setup.sh again.")
    if path:
        practice = json.load(open(os.path.join(HERE, f"practice_{split}.json")))
        print(f"Learning from {len(practice)} practice runs...", flush=True)
        with ThreadPoolExecutor(workers) as pool: notes = [n for made in pool.map(lambda r: notes_from(path, r), practice) for n in made]
        memory = remember(notes)
    def one(task):
        advice = ""
        if memory:
            advice = Student(path).call(memory, do="recall", instruction=instruction_of(task[1]))
        result = {"id": task[0], "advice": advice, **run(task[1], advice)}
        done.append(result["passed"])
        print(f"{len(done):3} of {len(tasks)}  {'pass' if result['passed'] else 'fail'}  {task[1]}", flush=True)
        return result
    print(f"Sitting the exam: {len(tasks)} tries, about {"15 to 25" if LOCAL else round(len(tasks) / 7)} minutes...", flush=True)
    try:
        with ThreadPoolExecutor(workers) as pool: return list(pool.map(one, tasks))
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
    checks = 100 * sum(sum(c["passed"] for c in r["checks"]) / max(1, len(r["checks"])) for r in results) / len(results)
    print(f"{'Checks passed':22}{checks:.0f}%   a try passes only if all its checks do")
    json.dump([r for r in results if not r["passed"]], open("mistakes.json", "w"), indent=1)
    open("mistakes.md", "w").write(summary(results))
    new = not os.path.exists("experiments.csv")
    with open("experiments.csv", "a", newline="") as f:
        if new: csv.writer(f).writerow(["when", "exam", "change", "passed", "of", *areas, "cost", "checks %"])
        csv.writer(f).writerow([f"{datetime.now():%Y-%m-%d %H:%M}", split, change, total, len(results), *(sum(v) for v in areas.values()), round(cost, 3), round(checks)])
    print("Read mistakes.md for why tasks failed, and mistakes.json for everything the agent did. Every run is logged in experiments.csv.")
