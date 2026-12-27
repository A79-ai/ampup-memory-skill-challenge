"""The only file you change. Python's standard library only, 2,500 characters at most.

memory is your shop's AmpUp Memory:
    memory.add(text)            saves a note and returns its id
    memory.search(words, k=5)   returns up to k notes, best match first: {"id", "text", "score", "day"}
    memory.forget(id)           deletes a note, so no search finds it again"""


def remember(memory, day, cases):
    """Runs every night. Save what's worth keeping, and forget what's out of date.

    cases   today's ten: {"text", "customer", "answer", "right", "reason"}. "text" is the whole case, ending with the right answer.
    Every note must be copied from one of today's "text"s, word for word: all of it, or any one piece of it."""
    for case in cases:
        memory.add(case["text"])


def recall(memory, day, customer):
    """Runs before each customer. Return the notes the AI reads before it answers, most important first.

    Here you can only search. Return each note's text exactly as search gave it.
    They fill a slot of 100 tokens; whatever doesn't fit is left out."""
    return [note["text"] for note in memory.search(customer, k=5)]
