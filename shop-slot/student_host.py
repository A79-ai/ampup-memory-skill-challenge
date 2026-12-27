"""Runs memory.py on its own, away from the scorer. It never sees an answer before the shop closes for the day."""
import importlib.util, json, os, sys

wire = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)

def send(**message):
    wire.write(json.dumps(message) + "\n"); wire.flush()

def ask(**message):
    send(**message); return json.loads(sys.stdin.readline())["back"]

class ShopMemory:
    """The shop's AmpUp Memory. The scorer holds the real one and makes each of these calls on it."""
    def add(self, text): return ask(add=str(text))
    def search(self, query, k=5): return ask(search=str(query), k=int(k))
    def forget(self, id): return ask(forget=str(id))

def run(call):
    spec = importlib.util.spec_from_file_location("memory", sys.argv[1])
    student = importlib.util.module_from_spec(spec); spec.loader.exec_module(student)
    if call["do"] == "remember": student.remember(ShopMemory(), call["day"], call["cases"]); send(result=[])
    else: send(result=[str(n) for n in student.recall(ShopMemory(), call["day"], call["customer"])])

while line := sys.stdin.readline():
    if not (child := os.fork()): run(json.loads(line)); break  # a fresh process each time, so nothing carries over in variables
    if os.waitpid(child, 0)[1]: sys.exit(1)
