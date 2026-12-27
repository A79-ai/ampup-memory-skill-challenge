"""The only file you change. Python's standard library only, 2,500 characters at most."""


def remember(day, cases):
    """Called every night. Return the notes to save in AmpUp Memory.

    cases   today's ten: {"text", "customer", "answer", "right", "reason"}. "text" is the whole case, ending with the right answer.
    Every note must be copied from one case's "text", word for word: all of it, or any one piece of it."""
    return [c["text"] for c in cases]


def recall(day, customer, search):
    """Pick the notes the AI reads before it answers this customer, most important first.

    search("words", k=5) returns up to k saved notes, best match first: {"text", "day"}.
    Return notes exactly as search gave them. They fill a slot of 100 tokens; whatever doesn't fit is left out."""
    return [n["text"] for n in search(customer, k=5)]
