"""Not to be changed. Opens every shop for six days and scores your memory.py.

    python score.py "what I changed"      your memory.py
    python score.py --no-memory           the score to beat first
    python score.py --best-notes          the ceiling: the slot is filled by someone who knows the right answer
    python score.py --told-the-rules      the AI is handed every rule, with no limit"""
import argparse, csv, importlib.metadata, json, os, re, shutil, subprocess, sys, tempfile, threading, time, uuid
from concurrent.futures import ThreadPoolExecutor as Pool
from datetime import datetime
import httpx
from ampup_memory import Memory

ACTIONS, CHANGE = ["REFUND", "CREDIT", "EXCHANGE", "REPAIR", "REFUSE", "MANAGER"], 4
HERE, LIMIT = os.path.dirname(os.path.abspath(__file__)), 100  # LIMIT: tokens in the memory slot
URL, MODEL = "https://openrouter.ai/api/v1", "qwen/qwen3-14b"  # the same AI for everyone
OFF = {"reasoning": {"enabled": False}}  # no thinking out loud
if os.environ.get("LLM_KEY") == "local": URL, MODEL, OFF = "http://127.0.0.1:11434/v1", "qwen3:14b", {"reasoning_effort": "none"}  # the free Kaggle notebook
LOCKED = os.environ.get("LOCKED") == "1"  # set by grade.py: memory.py runs in Docker, with no network and no files
for name, want in {"ampup-memory": "0.3.29", "ampup-memory-cli": "0.2.50"}.items():
    if importlib.metadata.version(name) != want: raise SystemExit(f"The challenge uses {name} {want}. Run: pip install -r requirements.txt")
web, spent, lock = httpx.Client(timeout=120, limits=httpx.Limits(max_connections=60)), [0.0, 0], threading.Lock()

PROMPT = """You work at the returns desk of a shop. The shop has its own rules, and they may surprise you.
{slot}
Customer: {customer}

REFUND = money back, CREDIT = store credit, EXCHANGE = swap it, REPAIR = fix it, REFUSE = say no, MANAGER = call the manager.
Reply with one of these words and nothing else: REFUND, CREDIT, EXCHANGE, REPAIR, REFUSE, MANAGER."""

def tokens(text): return len(re.findall(r"\w+|[^\w\s]", text))  # a word, a number or a punctuation mark

def model(prompt, most):
    problem = ""
    for wait in (0, 1, 3, 8, 20, 40):
        time.sleep(wait)
        try:
            r = web.post(URL + "/chat/completions", headers={"Authorization": "Bearer " + os.environ["LLM_KEY"]},
                         json={"model": MODEL, "temperature": 0, "max_tokens": most, **OFF, "messages": [{"role": "user", "content": prompt}]})
            if r.status_code == 200 and r.json().get("choices") and r.json()["choices"][0]["message"].get("content"):
                u = r.json().get("usage", {})
                with lock: spent[0] += u.get("cost") or (u.get("cost_details") or {}).get("upstream_inference_cost") or 0; spent[1] += 1
                return r.json()["choices"][0]["message"]["content"]
            problem = f"{r.status_code} {r.text[:200]}"
            if r.status_code in (400, 401, 402, 403, 404): break
        except (httpx.TransportError, json.JSONDecodeError) as e: problem = repr(e)
    raise RuntimeError("model call failed: " + problem)

class Shop:
    """One shop's AmpUp Memory, with the rules on what student code may do with it."""
    def __init__(self, folder): self.store, self.days, self.ids = Memory(folder, timeout=300), {}, {}  # days: each saved note, and the last day it was saved

    def do(self, m, call):
        """Makes one call that memory.py asked for."""
        if "search" in m:
            found = self.store.search(m["search"][:2000], k=max(1, min(m["k"], 50))) if m["search"].strip() else []
            return [{"id": x["id"], "text": x["text"], "score": x["score"], "day": self.days[x["text"]]} for x in found if x["text"] in self.days]
        if call["do"] != "remember": raise RuntimeError("recall() can only search. Add and forget notes in remember().")
        if "add" in m:
            note = m["add"].strip()
            if not note or not any(note in c["text"] for c in call["cases"]): raise RuntimeError(f"This note isn't copied from one of today's cases: {note[:80]!r}")
            id = self.store.add(note); self.days[note], self.ids[id] = call["day"], note; return id
        if m["forget"] not in self.ids: raise RuntimeError(f"There's no note with this id to forget: {m['forget'][:80]!r}")
        self.store.forget(m["forget"]); del self.days[self.ids.pop(m["forget"])]

def student(path, shop, calls):
    """Runs memory.py for a list of calls, each in a process of its own, and returns the answers in order."""
    host, name = os.path.join(HERE, "student_host.py"), "shop-" + uuid.uuid4().hex
    command = ["docker", "run", "--rm", "-i", "--name", name, "--network", "none", "--read-only", "--cap-drop", "ALL", "--user", "65534", "--memory", "256m", "--pids-limit", "64",
               "-v", f"{host}:/host.py:ro", "-v", f"{path}:/memory.py:ro", "python:3.12-slim", "python", "-I", "/host.py", "/memory.py"] if LOCKED else [sys.executable, "-I", host, path]
    p = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]} if LOCKED else {"PATH": "/usr/bin:/bin"})
    late, results = [], []
    def stop():
        late.append(1); p.kill()
        if LOCKED: subprocess.run(["docker", "kill", name], capture_output=True)
    timer = threading.Timer(120, stop); timer.start()
    def send(m):
        try: p.stdin.write(json.dumps(m) + "\n"); p.stdin.flush()
        except BrokenPipeError: pass  # it has stopped; the next read says why
    try:
        send(calls[0])
        while True:
            line = p.stdout.readline()
            if not line: raise RuntimeError("memory.py took over two minutes for one day." if late else "memory.py stopped. See the error above.")
            m = json.loads(line)
            if "result" in m:
                results.append(m["result"])
                if len(results) == len(calls): return results
                send(calls[len(results)]); continue
            send({"back": shop.do(m, calls[len(results)])})
    finally: timer.cancel(); p.kill(); p.wait()

def answer(customer, slot):
    said = model(PROMPT.format(customer=customer, slot=f"\nWhat you remember from this shop:\n{slot}\n" if slot else ""), 200)
    found = re.findall("|".join(ACTIONS), said.upper())
    return found[-1] if found else "NONE"

def fill(notes, days):
    """The memory slot: the student's notes in order, until the next one doesn't fit. Only saved notes get in."""
    slot, room = [], LIMIT
    for n in dict.fromkeys(notes):
        if n not in days: raise RuntimeError(f"recall() returned text that isn't a note in memory now: {n[:80]!r}")
        if tokens(n) <= room: slot.append(f"- Day {days[n]}: {n}"); room -= tokens(n)
    return "\n".join(slot)

def text(case): return f"{case['customer']} Right answer: {case['right']}. {case['reason']}"

def best(row, log):
    """The ceiling: the newest earlier cases from this shop with the same reason or, failing that, the same right answer."""
    old = [r for r in reversed(log) if r["day"] < row["day"] and r["right"] == row["right"]]
    old.sort(key=lambda r: r["reason"] != row["reason"])
    days = {text(r): r["day"] for r in reversed(old)}
    return fill([text(r) for r in old], days)

def play(number, shop, how, workers):
    """One shop, six days. Customers in a day are answered with what was learned by the night before."""
    folder, log = tempfile.mkdtemp(prefix="shop-"), []; memory = Shop(folder) if how.endswith(".py") else None
    try:
        for day, rows in enumerate(shop["days"], 1):
            slots = student(how, memory, [{"do": "recall", "day": day, "customer": r["customer"]} for r in rows]) if memory else [None] * len(rows)
            def serve(row, notes):
                if memory: slot = fill(notes, memory.days)
                elif how == "--best-notes": slot = best({**row, "day": day}, log)
                else: slot = shop["rules"][day >= CHANGE] if how == "--told-the-rules" else ""
                said = answer(row["customer"], slot)
                return {"shop": number, "day": day, **row, "slot": slot, "answer": said, "correct": said == row["right"]}
            done = list(workers.map(serve, rows, slots)); log += done
            if memory and day < len(shop["days"]):
                cases = [{"text": text(d), **{k: d[k] for k in ("customer", "answer", "right", "reason")}} for d in done]
                student(how, memory, [{"do": "remember", "day": day, "cases": cases}])
    finally:
        if memory: memory.store.close()
        shutil.rmtree(folder, ignore_errors=True)
    return log

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("note", nargs="?", default=""); a.add_argument("--no-memory", action="store_true"); a.add_argument("--told-the-rules", action="store_true"); a.add_argument("--best-notes", action="store_true")
    a.add_argument("--memory", default="memory.py"); a.add_argument("--shops", default=os.path.join(HERE, "practice.json"))
    a = a.parse_args(); how = "--no-memory" if a.no_memory else "--told-the-rules" if a.told_the_rules else "--best-notes" if a.best_notes else os.path.abspath(a.memory)
    if how.endswith(".py") and os.path.getsize(how) > 2_500: raise SystemExit("memory.py is over 2,500 characters. Make it simpler.")
    if not os.environ.get("LLM_KEY"): raise SystemExit("Set LLM_KEY first. See the README.")
    began, shops = time.time(), json.load(open(a.shops))
    print(f"{len(shops)} shops, six days, ten customers a day. This takes a minute or two.", flush=True)
    with Pool(8) as open_shops, Pool(40) as workers:
        try: log = [r for part in open_shops.map(lambda s: play(s[0], s[1], how, workers), enumerate(shops, 1)) for r in part]
        except RuntimeError as e: open_shops.shutdown(wait=False, cancel_futures=True); raise SystemExit(f"\nStopped: {e}")
    rate = lambda rows: round(100 * sum(r["correct"] for r in rows) / len(rows))
    for d in range(1, 7): v = rate([r for r in log if r["day"] == d]); print(f"day {d}  {'#' * (v // 2):<50} {v}%" + ("   some rules changed" if d == CHANGE else ""))
    last = [r for r in log if r["day"] > 4]
    print(f"SCORE {rate(last)}%  ({sum(r['correct'] for r in last)} of {len(last)} customers on days 5 and 6)   {time.time() - began:.0f} seconds, ${spent[0]:.2f}")
    json.dump(log, open("log.json", "w"), indent=1)
    with open("mistakes.md", "w") as f:
        f.write(f"# Mistakes on days 5 and 6: {len(last) - sum(r['correct'] for r in last)} of {len(last)}\n")
        for r in last:
            if not r["correct"]: f.write(f"\n**Shop {r['shop']}, day {r['day']}.** {r['customer']}\n\n- The AI said {r['answer']}. Right: {r['right']}. {r['reason']}\n- It remembered: {' '.join(r['slot'].split()) or '(nothing)'}\n")
    new = not os.path.exists("experiments.csv")
    with open("experiments.csv", "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["when", "score", "version", "note", "dollars"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), rate(last), "no memory" if a.no_memory else "told the rules" if a.told_the_rules else "best notes" if a.best_notes else os.path.basename(how), a.note, round(spent[0], 3)])
    print("Read mistakes.md to see what went wrong. log.json has every customer.")
