"""Not to be changed. Runs memory.py apart from the scorer, and saves its notes in AmpUp Memory."""
import hashlib, importlib.metadata, json, os, shutil, subprocess, sys, threading
from datetime import datetime, timezone
from ampup_memory import Memory, micros
from agent import model
from box import HERE, IMAGE

LOCKED = os.environ.get("LOCKED") == "1"  # set by grade.py: memory.py runs in Docker, with no network and no files
for name, want in {"ampup-memory": "0.3.29", "ampup-memory-cli": "0.2.50"}.items():
    have = importlib.metadata.version(name)
    if have != want: raise SystemExit(f"{name} is {have}, but the challenge uses {want}. Run: pip install -r requirements.txt")

class Student:
    """One call into memory.py."""
    def __init__(self, path, seconds=900):
        path = os.path.abspath(path)
        if os.path.getsize(path) > 20_000: raise SystemExit("memory.py is over 20 KB. Keep it to code a person can read.")
        host = os.path.join(HERE, "student_host.py")
        command = ["docker", "run", "--rm", "-i", "--network", "none", "--read-only", "--cap-drop", "ALL", "--user", "65534", "--memory", "512m",
                   "--pids-limit", "64", "-v", f"{host}:/host.py:ro", "-v", f"{path}:/memory.py:ro", IMAGE, "python", "-I", "/host.py", "/memory.py"] \
            if LOCKED else [sys.executable, "-I", host, path]
        env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]} if LOCKED else {"PATH": "/usr/bin:/bin"}
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        self.timer = threading.Timer(seconds, self.process.kill)
        self.timer.start()

    def send(self, message):
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def call(self, memory=None, asks=0, **message):
        try:
            self.send(message)
            while True:
                line = self.process.stdout.readline()
                if not line: raise SystemExit("memory.py stopped or took too long. See the error above.")
                reply = json.loads(line)
                if "result" in reply: return reply["result"]
                if "ask" in reply:
                    if asks == 0: raise SystemExit("make_notes() asked the model more than 5 times for one run.")
                    asks -= 1
                    self.send({"said": model([{"role": "user", "content": reply["ask"][:60_000]}])[0].get("content") or ""})
                else:
                    words = reply["search"].strip()
                    self.send({"found": [r["text"] for r in memory.search(words, k=max(1, min(reply["k"], 50)))] if words else []})
        finally:
            self.timer.cancel()
            self.process.kill()
            self.process.wait()

def notes_from(path, run):
    """make_notes() for one practice run. The answer is kept, so an unchanged memory.py learns the same thing again."""
    key = hashlib.sha256((open(path).read() + json.dumps(run) + os.environ["LLM_MODEL"]).encode()).hexdigest()[:16]
    saved = os.path.join("learned", key + ".json")
    if not os.path.exists(saved):
        notes = Student(path).call(do="make_notes", asks=5, run=run)
        os.makedirs("learned", exist_ok=True)
        json.dump(notes, open(saved, "w"), indent=1)
    return json.load(open(saved))

def remember(notes):
    """A new AmpUp Memory that holds these notes."""
    shutil.rmtree("store", ignore_errors=True)
    memory = Memory("store", timeout=300)
    when = micros(datetime(2026, 1, 1, tzinfo=timezone.utc))
    rows = [{"source": f"note:{i}", "body": text, "occurred_at": when, "acl": ["group:local"]} for i, text in enumerate(notes) if text.strip()]
    for i in range(0, len(rows), 200): memory.client.ingest(rows[i:i + 200])
    return memory
