"""The only file you change. Python's standard library only, 2,500 characters at most."""


def remember(day, customers, search, ask):
    """Called every night. Return a list of texts; each becomes one note in AmpUp Memory.

    customers         today's ten: {"customer", "answer", "right", "correct", "reason"}
    search("words")   finds notes from earlier nights
    ask("a prompt")   asks the same model a question. At most 5 calls a night, 4,000 characters each."""
    return [f"Day {day}. {c['customer']} Wrong answer: {c['answer']}. Right answer: {c['right']}. {c['reason']}" for c in customers if not c["correct"]]


def recall(day, customer, search):
    """What the helper reads before it answers one customer. Only the first 200 characters count.

    search("words", k=5) returns up to k matching notes, best first."""
    return "\n".join(search(customer, k=3))
