"""For faculty. Grades one team's memory.py on 12 hidden shops, from your own clean copy of this folder.

    python grade.py path/to/their/memory.py

Student code runs in Docker with no network, no files and no key. The hidden shops have kinds of rule students never see."""
import os, subprocess, sys

if len(sys.argv) != 2: raise SystemExit(__doc__)
here, path = os.path.dirname(os.path.abspath(__file__)), os.path.abspath(sys.argv[1])
if not os.path.exists(os.path.join(here, "hidden.json")): raise SystemExit("hidden.json is missing. Ask AmpUp for it.")
if subprocess.run(["docker", "pull", "-q", "python:3.12-slim"]).returncode: raise SystemExit("Docker couldn't get its Python image. Is it running?")
sys.exit(subprocess.run([sys.executable, "score.py", "graded", "--memory", path, "--shops", "hidden.json"], cwd=here, env={**os.environ, "LOCKED": "1"}).returncode)
