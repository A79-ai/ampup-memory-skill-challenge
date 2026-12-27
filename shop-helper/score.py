"""Not to be changed. Opens every shop for six days and scores your memory.py.

    python score.py "what I changed"      your memory.py
    python score.py --no-memory           the score to beat first
    python score.py --told-the-rules      the ceiling: the AI is handed every rule"""
import argparse, csv, importlib.metadata, json, os, re, shutil, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor as Pool
from datetime import datetime, timedelta, timezone
import httpx
from ampup_memory import Memory, micros

ACTIONS, CHANGE = ["REFUND", "CREDIT", "EXCHANGE", "REPAIR", "REFUSE", "MANAGER"], 4
HERE, LIMIT = os.path.dirname(os.path.abspath(__file__)), 200
LOCKED = os.environ.get("LOCKED") == "1"  # set by grade.py: memory.py runs in Docker, with no network and no files
for name, want in {"ampup-memory": "0.3.29", "ampup-memory-cli": "0.2.50"}.items():
    if importlib.metadata.version(name) != want: raise SystemExit(f"The challenge uses {name} {want}. Run: pip install -r requirements.txt")
LOCAL = os.environ.get("LLM_KEY") == "local"  # the free Kaggle notebook: a slower AI on the same computer
QUIET = {"reasoning_effort": "none"} if LOCAL else {"reasoning": {"enabled": False}}  # no thinking out loud
web, spent, lock = httpx.Client(timeout=900 if LOCAL else 120, limits=httpx.Limits(max_connections=60)), [0.0, 0], threading.Lock()

def model(prompt, tokens):
    problem = ""
    for wait in (0, 2, 5, 15, 40):
        time.sleep(wait)
        try:
            r = web.post(os.environ["LLM_URL"] + "/chat/completions", headers={"Authorization": "Bearer " + os.environ["LLM_KEY"]},
                         json={"model": os.environ["LLM_MODEL"], "temperature": 0, "max_tokens": tokens, **QUIET, "messages": [{"role": "user", "content": prompt}]})
            if r.status_code == 200 and r.json().get("choices") and r.json()["choices"][0]["message"].get("content"):
                u = r.json().get("usage", {})
                with lock: spent[0] += u.get("cost") or (u.get("cost_details") or {}).get("upstream_inference_cost") or 0; spent[1] += 1
                return r.json()["choices"][0]["message"]["content"]
            problem = f"{r.status_code} {r.text[:200]}"
            if r.status_code in (400, 401, 402, 403, 404): break
        except (httpx.TransportError, json.JSONDecodeError) as e: problem = repr(e)
    raise RuntimeError("model call failed: " + problem)

def student(path, store, **call):
    host = os.path.join(HERE, "student_host.py")
    command = ["docker", "run", "--rm", "-i", "--network", "none", "--read-only", "--cap-drop", "ALL", "--user", "65534", "--memory", "256m", "--pids-limit", "64",
               "-v", f"{host}:/host.py:ro", "-v", f"{path}:/memory.py:ro", "python:3.12-slim", "python", "-I", "/host.py", "/memory.py"] if LOCKED else [sys.executable, "-I", host, path]
    p = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]} if LOCKED else {"PATH": "/usr/bin:/bin"})
    timer = threading.Timer(3600 if LOCAL else 300, p.kill); timer.start(); asks = 5
    def send(m): p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
    try:
        send(call)
        while True:
            line = p.stdout.readline()
            if not line: raise RuntimeError("memory.py stopped. See the error above.")
            m = json.loads(line)
            if "result" in m: return m["result"]
            if "ask" in m:
                if not asks: raise RuntimeError("remember() asked the model more than 5 times in one night.")
                asks -= 1; send({"said": model(m["ask"][:4_000], 1500)})
            else: send({"found": [x["text"] for x in store.search(m["search"][:2000], k=max(1, min(m["k"], 50)))] if m["search"].strip() else []})
    finally: timer.cancel(); p.kill(); p.wait()

def answer(customer, advice):
    said = model("You work at the returns desk of a shop. Decide what to do for this customer.\n\n" + (f"What you remember:\n{advice}\n\n" if advice.strip() else "") +
                 f"Customer: {customer}\n\nREFUND = money back, CREDIT = store credit, EXCHANGE = swap it, REPAIR = fix it, REFUSE = say no, MANAGER = call the manager.\n"
                 f"This shop's rules may surprise you. Reply with one of these words and nothing else, no explanation: {', '.join(ACTIONS)}.", 400)
    found = re.findall("|".join(ACTIONS), said.upper())
    return found[-1] if found else "NONE"

def play(n, shop, how, workers):
    """One shop, six days. Customers in a day are answered with what was learned by the night before."""
    folder = tempfile.mkdtemp(prefix="shop-"); store = Memory(folder, timeout=300) if how.endswith(".py") else None
    log = []
    try:
        for day, rows in enumerate(shop["days"], 1):
            def serve(row):
                advice = student(how, store, do="recall", day=day, customer=row["customer"])[:LIMIT] if store else shop["rules"][day >= CHANGE] if how == "--told-the-rules" else ""
                said = answer(row["customer"], advice)
                return {"shop": n, "day": day, **row, "advice": advice, "answer": said, "correct": said == row["right"]}
            done = list(workers.map(serve, rows)); log += done
            if store and day < len(shop["days"]):
                notes = student(how, store, do="remember", day=day, customers=[{k: d[k] for k in ("customer", "answer", "right", "correct", "reason")} for d in done])
                when = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=day)
                rows_ = [{"source": f"note:day{day}-{i}", "body": t, "occurred_at": micros(when), "acl": ["group:local"]} for i, t in enumerate(notes) if t.strip()]
                if rows_: store.client.ingest(rows_)
    finally:
        if store: store.close()
        shutil.rmtree(folder, ignore_errors=True)
    return log

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("note", nargs="?", default=""); a.add_argument("--no-memory", action="store_true"); a.add_argument("--told-the-rules", action="store_true")
    a.add_argument("--memory", default="memory.py"); a.add_argument("--shops", default=os.path.join(HERE, "practice.json"))
    a = a.parse_args(); how = "--no-memory" if a.no_memory else "--told-the-rules" if a.told_the_rules else os.path.abspath(a.memory)
    if how.endswith(".py") and os.path.getsize(how) > 2_500: raise SystemExit("memory.py is over 2,500 characters. Make it simpler.")
    if missing := [k for k in ("LLM_URL", "LLM_KEY", "LLM_MODEL") if not os.environ.get(k)]: raise SystemExit("Set " + ", ".join(missing) + " first. See the README.")
    began, shops = time.time(), json.load(open(a.shops))
    print(f"{len(shops)} shops, six days, ten customers a day. This takes about a minute, or 3 to 5 on Kaggle.", flush=True)
    with Pool(4 if LOCKED else 8) as open_shops, Pool(12 if LOCKED else 40) as workers: log = [r for part in open_shops.map(lambda s: play(s[0], s[1], how, workers), enumerate(shops, 1)) for r in part]
    rate = lambda rows: round(100 * sum(r["correct"] for r in rows) / len(rows))
    for d in range(1, 7): v = rate([r for r in log if r["day"] == d]); print(f"day {d}  {'#' * (v // 2):<50} {v}%" + ("   some rules changed" if d == CHANGE else ""))
    last = [r for r in log if r["day"] > 4]
    print(f"SCORE {rate(last)}%  ({sum(r['correct'] for r in last)} of {len(last)} customers on days 5 and 6)   {time.time() - began:.0f} seconds, ${spent[0]:.2f}")
    json.dump(log, open("log.json", "w"), indent=1)
    with open("mistakes.md", "w") as f:
        f.write(f"# Mistakes on days 5 and 6: {len(last) - sum(r['correct'] for r in last)} of {len(last)}\n")
        for r in last:
            if not r["correct"]: f.write(f"\n**Shop {r['shop']}, day {r['day']}.** {r['customer']}\n\n- The AI said {r['answer']}. Right: {r['right']}. {r['reason']}\n- It remembered: {' '.join(r['advice'].split()) or '(nothing)'}\n")
    new = not os.path.exists("experiments.csv")
    with open("experiments.csv", "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["when", "score", "version", "note", "dollars"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), rate(last), "no memory" if a.no_memory else "told the rules" if a.told_the_rules else os.path.basename(how), a.note, round(spent[0], 3)])
    print("Read mistakes.md to see what went wrong. log.json has every customer.")
