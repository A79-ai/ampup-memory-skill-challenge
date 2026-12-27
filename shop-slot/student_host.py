"""Runs memory.py on its own, away from the scorer. It never sees an answer before the shop closes for the day."""
import importlib.util, json, os, sys

wire = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)

def send(**message):
    wire.write(json.dumps(message) + "\n"); wire.flush()

def search(words, k=5):
    send(search=str(words), k=int(k)); return json.loads(sys.stdin.readline())["found"]

def run(call):
    spec = importlib.util.spec_from_file_location("memory", sys.argv[1])
    student = importlib.util.module_from_spec(spec); spec.loader.exec_module(student)
    if call["do"] == "remember": send(result=[str(n) for n in student.remember(call["day"], call["cases"])])
    else: send(result=[str(n) for n in student.recall(call["day"], call["customer"], search)])

while line := sys.stdin.readline():
    if not (child := os.fork()): run(json.loads(line)); break  # a fresh process each time, so nothing carries over in variables
    if os.waitpid(child, 0)[1]: sys.exit(1)
