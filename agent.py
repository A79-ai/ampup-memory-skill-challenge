"""The fixed agent. It works on one task inside Docker, with a shell and no internet, then the task's own tests grade it."""
import json, os, re, subprocess, time, uuid
import httpx

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE, TURNS, ADVICE_LIMIT = "skill-challenge:1", 40, 4000  # ADVICE_LIMIT: characters, about 1,000 tokens
TOOL = [{"type": "function", "function": {"name": "bash", "description": "Run a bash command in /root/task and get its output.",
         "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}]

def model(messages, tools=None):
    problem = ""
    for wait in (0, 3, 10, 30, 60):
        time.sleep(wait)
        try:
            r = httpx.post(os.environ["LLM_URL"] + "/chat/completions", timeout=300, headers={"Authorization": "Bearer " + os.environ["LLM_KEY"]},
                           json={"model": os.environ["LLM_MODEL"], "temperature": 0, "messages": messages, "max_tokens": 8000, **({"tools": tools} if tools else {})})
            if r.status_code == 200 and r.json().get("choices"): return r.json()["choices"][0]["message"], r.json().get("usage", {})
            problem = f"{r.status_code} {r.text[:300]}"
            if r.status_code == 400 and tools and "tool" in r.text.lower():  # it called a tool that doesn't exist
                return {"role": "assistant", "content": "(I made a malformed tool call.)", "retry": True}, {}
            if r.status_code in (401, 402, 403, 404): break
        except (httpx.TransportError, json.JSONDecodeError) as e: problem = repr(e)
    raise RuntimeError(f"model call failed: {problem}")

def docker(*args, **more): return subprocess.run(["docker", *args], capture_output=True, text=True, errors="replace", **more)

def ready():
    """Build the agent's Docker image if this computer doesn't have it."""
    if docker("image", "inspect", IMAGE).returncode:
        print("Building the agent's Docker image once...")
        built = docker("build", "-t", IMAGE, HERE, "-f", os.path.join(HERE, "Dockerfile"))
        if built.returncode: raise SystemExit("Docker couldn't build the image. Is it running?\n" + built.stderr[-800:])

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
    messages, log, cost = [{"role": "user", "content": prompt}], [], 0
    docker("run", "-d", "--rm", "--name", box, "--network", "none", "--memory", "2g", "--pids-limit", "256", IMAGE, "sleep", "3600", check=True)
    try:
        docker("cp", os.path.join(folder, "environment") + "/.", f"{box}:/root/task", check=True)
        docker("exec", box, "rm", "-f", "/root/task/Dockerfile")
        for _ in range(TURNS):
            said, usage = model(messages, TOOL)
            cost += usage.get("cost") or (usage.get("cost_details") or {}).get("upstream_inference_cost") or 0
            messages.append({k: v for k, v in said.items() if k in ("role", "content", "tool_calls") and v})
            if said.get("content"): log.append("Agent: " + said["content"])
            if said.get("retry"):
                messages.append({"role": "user", "content": "The only tool is bash, with one argument: command. Carry on."})
                continue
            if not said.get("tool_calls"): break
            for call in said["tool_calls"]:
                try: command = json.loads(call["function"]["arguments"])["command"]
                except (ValueError, KeyError, TypeError): command = "echo 'Send valid JSON with a command.'"
                try: out = docker("exec", "-i", box, "timeout", "120", "bash", "-c", command, timeout=150)
                except subprocess.TimeoutExpired: out = None
                text = cut((out.stdout + out.stderr) or "(no output)", 8000) if out else "The command took too long."
                log += ["Ran: " + command, "Output: " + cut(text, 1500)]
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": text})
        docker("cp", os.path.join(folder, "tests"), f"{box}:/tests", check=True)
        docker("exec", "-e", "PROJECT_ROOT=/root/task", "-e", "HARBOR_LOG_DIR=/logs/verifier", box, "timeout", "300", "bash", "/tests/test.sh")
        checks = []
        for part in ("outcome", "process"):
            found = docker("exec", box, "cat", f"/logs/verifier/{part}_report.json").stdout
            for group in (json.loads(found) if found else {}).values():
                for c in group.get("results", []) if isinstance(group, dict) else []:
                    checks.append({"check": c["name"], "passed": bool(c["passed"]), "message": cut(c.get("error") or "", 600)})
        if not checks:
            found = docker("exec", box, "cat", "/logs/verifier/reward.json").stdout
            reward = json.loads(found) if found else {}
            checks = [{"check": k, "passed": v == 1.0, "message": "" if v == 1.0 else "failed"} for k, v in reward.items() if k in ("outcome_passed", "process_passed")]
    finally: docker("rm", "-f", box)
    return {"task": task, "instruction": instruction, "transcript": "\n".join(log), "checks": checks, "turns": len([m for m in messages if m["role"] == "assistant"]),
            "passed": bool(checks) and all(c["passed"] for c in checks), "cost": cost}
