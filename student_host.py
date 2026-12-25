"""Runs the student's memory.py on its own, away from the scorer. It gets questions and search results, never answers."""
import importlib.util, json, os, sys

wire = os.fdopen(os.dup(1), "w")  # the scorer listens here
os.dup2(2, 1)                     # a print() in memory.py goes to the terminal instead

def send(**message):
    wire.write(json.dumps(message) + "\n")
    wire.flush()

spec = importlib.util.spec_from_file_location("memory", sys.argv[1])
student = importlib.util.module_from_spec(spec)
spec.loader.exec_module(student)

def ask(prompt):
    send(ask=str(prompt))
    return json.loads(sys.stdin.readline())["said"]

def search(words, k=5):
    send(search=str(words), k=int(k))
    return json.loads(sys.stdin.readline())["found"]

for line in sys.stdin:
    call = json.loads(line)
    if call["do"] == "make_notes": send(result=[str(note) for note in student.make_notes(call["run"], ask)])
    else: send(result=str(student.recall(search, call["instruction"])))
