"""The only file you change. Only Python's standard library."""


def make_notes(run, ask):
    """What to learn from one practice run. Return a list of texts; each becomes one note in AmpUp Memory.

    run["instruction"]   what the agent was told to do
    run["transcript"]    what it said, the commands it ran and what they printed
    run["checks"]        how it was graded: a list of {"check", "passed", "message"}
    run["passed"]        True only if every check passed. An exam task counts only then.
    ask("a prompt")      asks the same model a question. At most 5 calls per run."""
    failed = [f"- {c['check']}: {c['message']}" for c in run["checks"] if not c["passed"]]
    return [f"Task: {run['instruction'][:600]}\nFailed checks:\n" + "\n".join(failed)]


def recall(search, instruction):
    """The advice the agent gets before a new exam task. Only the first 4,000 characters count, about 1,000 tokens.

    search("some words", k=5) looks in AmpUp Memory and returns up to k matching notes, best first.
    From a long note it returns only the part that matches best, about 600 characters."""
    return "\n\n".join(search(instruction, k=3))
