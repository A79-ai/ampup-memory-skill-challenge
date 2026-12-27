"""A one-minute warm-up: save three notes in AmpUp Memory, search them, then forget one."""
import tempfile
from ampup_memory import Memory

memory = Memory(tempfile.mkdtemp(), timeout=300)  # a new, empty memory in a folder on this computer

boots = memory.add("I'd like to return these boots. I got them 12 days ago. Right answer: CREDIT. That's what we do with shoes.")
memory.add("Can I bring back this jacket? I got it 26 days ago. Right answer: REFUSE. We never take back clothes.")
memory.add("This blender hums. I got it 5 days ago. Right answer: REPAIR. That's what we do with kitchen things.")

def show(words):
    print(f"\nSearch: {words}")
    for note in memory.search(words, k=3) or [{"text": "(nothing found)"}]:
        print("  ", note["text"])

show("I want to return some boots")
show("jacket")
show("jeans")   # clothes too, but does it find the jacket?

memory.forget(boots)
show("I want to return some boots")   # the boots note is gone
memory.close()
