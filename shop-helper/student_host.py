"""Runs memory.py on its own, away from the scorer. It never sees an answer before the shop closes for the day."""
import importlib.util, json, os, sys

wire = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)

def send(**message):
    wire.write(json.dumps(message) + "\n"); wire.flush()

def ask(prompt):
    send(ask=str(prompt)); return json.loads(sys.stdin.readline())["said"]

def search(words, k=5):
    send(search=str(words), k=int(k)); return json.loads(sys.stdin.readline())["found"]

spec = importlib.util.spec_from_file_location("memory", sys.argv[1])
student = importlib.util.module_from_spec(spec); spec.loader.exec_module(student)
call = json.loads(sys.stdin.readline())
if call["do"] == "remember": send(result=[str(n) for n in student.remember(call["day"], call["customers"], search, ask)])
else: send(result=str(student.recall(call["day"], call["customer"], search)))
