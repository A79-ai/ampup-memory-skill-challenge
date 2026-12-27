"""The fixed agent. It works on one task in a box of its own (box.py), with a shell and no internet, then the task's own tests grade it."""
import itertools, json, os, re, subprocess, threading, time, uuid
import httpx
from box import HERE, put, sh, start, stop

TURNS, ADVICE_LIMIT = 40, 4000  # ADVICE_LIMIT: characters, about 1,000 tokens
LOCAL = os.environ.get("LLM_KEY") == "local"  # the free Kaggle notebook: the AI runs on the same computer
SMALL = "qwen3.5" in os.environ.get("LLM_MODEL", "")  # the free AI. It doesn't think out loud, and a try ends after this many tokens:
WRITES, READS = (10_000, 24_000) if SMALL else (10**9, 10**9)  # written in all, and read in one go
OPTIONS = {"max_tokens": 4000 if SMALL else 8000, **({"reasoning_effort": "none"} if LOCAL else {"reasoning": {"enabled": False}} if SMALL else {})}
mine, turn = threading.local(), itertools.count()
TOOL = [{"type": "function", "function": {"name": "bash", "description": "Run a bash command in /root/task and get its output.",
         "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}]

def address():
    """Kaggle runs one copy of the AI on each GPU. A worker always uses the same copy, which remembers what it has read."""
    urls = os.environ["LLM_URL"].split()
    if not hasattr(mine, "url"): mine.url = urls[next(turn) % len(urls)]
    return mine.url

def model(messages, tools=None):
    problem = ""
    for wait in (0, 3, 10, 30, 60):
        time.sleep(wait)
        try:
            r = httpx.post(address() + "/chat/completions", timeout=1800 if LOCAL else 300, headers={"Authorization": "Bearer " + os.environ["LLM_KEY"]},
                           json={"model": os.environ["LLM_MODEL"], "temperature": 0, "messages": messages, **OPTIONS, **({"tools": tools} if tools else {})})
            if r.status_code == 200 and r.json().get("choices"): return r.json()["choices"][0]["message"], r.json().get("usage", {})
            problem = f"{r.status_code} {r.text[:300]}"
            if (r.status_code == 400 or LOCAL and r.status_code == 500) and tools and "tool" in r.text.lower():  # it called a tool that doesn't exist
                return {"role": "assistant", "content": "(I made a malformed tool call.)", "retry": True}, {}
            if r.status_code in (401, 402, 403, 404): break
        except (httpx.TransportError, json.JSONDecodeError) as e: problem = repr(e)
    raise RuntimeError(f"model call failed: {problem}")

def cut(text, n): return text if len(text) <= n else text[:n // 2] + f"\n...[{len(text) - n} characters cut]...\n" + text[-n // 2:]

def instruction_of(task):
    """What the agent is told, without the benchmark's code for the task family, so memory has to match on content."""
    return re.sub(r"\b[Ee]\d-[Ll][Ss]\d(?:-[Tt]\d)?\b[:\-]?\s*", "", open(os.path.join(HERE, "tasks", task, "instruction.md")).read())

def run(task, advice=""):
    """Do one task. Returns what the agent did and how each check went."""
    folder, box = os.path.join(HERE, "tasks", task), "skill-" + uuid.uuid4().hex[:12]
    instruction = instruction_of(task)
    prompt = instruction + "\n\nWork with the bash tool. When you have finished and checked your work, reply without a tool call."
    if advice.strip(): prompt += "\n\n---\nAdvice from memory, learned from earlier runs of similar tasks:\n\n" + advice[:ADVICE_LIMIT]
    messages, log, cost, wrote = [{"role": "user", "content": prompt}], [], 0, 0
    try:
        start(box)
        put(box, os.path.join(folder, "environment"), "/root/task")
        sh(box, "rm", "-f", "/root/task/Dockerfile")
        for _ in range(TURNS):
            said, usage = model(messages, TOOL)
            cost += usage.get("cost") or (usage.get("cost_details") or {}).get("upstream_inference_cost") or 0
            wrote += usage.get("completion_tokens") or 0
            messages.append({k: v for k, v in said.items() if k in ("role", "content", "tool_calls") and v})
            if said.get("content"): log.append("Agent: " + said["content"])
            if said.get("retry"):
                messages.append({"role": "user", "content": "The only tool is bash, with one argument: command. Carry on."})
                continue
            if not said.get("tool_calls") or wrote > WRITES or (usage.get("total_tokens") or 0) > READS: break
            for call in said["tool_calls"]:
                try: command = json.loads(call["function"]["arguments"])["command"]
                except (ValueError, KeyError, TypeError): command = "echo 'Send valid JSON with a command.'"
                try: out = sh(box, "timeout", "120", "bash", "-c", command, timeout=150)
                except subprocess.TimeoutExpired: out = None
                text = cut((out.stdout + out.stderr) or "(no output)", 8000) if out else "The command took too long."
                log += ["Ran: " + command, "Output: " + cut(text, 1500)]
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": text})
        put(box, os.path.join(folder, "tests"), "/tests")
        sh(box, "timeout", "300", "bash", "/tests/test.sh", PROJECT_ROOT="/root/task", HARBOR_LOG_DIR="/logs/verifier")
        checks = []
        for part in ("outcome", "process"):
            found = sh(box, "cat", f"/logs/verifier/{part}_report.json").stdout
            for group in (json.loads(found) if found else {}).values():
                for c in group.get("results", []) if isinstance(group, dict) else []:
                    checks.append({"check": c["name"], "passed": bool(c["passed"]), "message": cut(c.get("error") or "", 600)})
        if not checks:
            found = sh(box, "cat", "/logs/verifier/reward.json").stdout
            reward = json.loads(found) if found else {}
            checks = [{"check": k, "passed": v == 1.0, "message": "" if v == 1.0 else "failed"} for k, v in reward.items() if k in ("outcome_passed", "process_passed")]
    finally: stop(box)
    return {"task": task, "instruction": instruction, "transcript": "\n".join(log), "checks": checks, "turns": len([m for m in messages if m["role"] == "assistant"]),
            "passed": bool(checks) and all(c["passed"] for c in checks), "cost": cost}
