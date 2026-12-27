"""For faculty. Grades one team's memory.py on 12 hidden shops, from your own clean copy of this folder.

    python grade.py path/to/their/memory.py

Student code runs in Docker with no network, no files and no key. The hidden shops have kinds of rule students never see."""
import os, shutil, subprocess, sys, tempfile

if len(sys.argv) != 2: raise SystemExit(__doc__)
here, path = os.path.dirname(os.path.abspath(__file__)), os.path.abspath(sys.argv[1])
if not os.path.isfile(path): raise SystemExit(f"There is no file at {path}")
if not os.path.exists(os.path.join(here, "hidden.json")): raise SystemExit("hidden.json is missing. Ask AmpUp for it.")
if subprocess.run(["docker", "pull", "-q", "python:3.12-slim"]).returncode: raise SystemExit("Docker couldn't get its Python image. Is it running?")
with tempfile.TemporaryDirectory(dir=here, prefix="grading-") as folder:
    os.chmod(folder, 0o755); copy = shutil.copyfile(path, os.path.join(folder, "memory.py")); os.chmod(copy, 0o644)
    failed = subprocess.run([sys.executable, "score.py", "graded " + sys.argv[1], "--memory", copy, "--shops", "hidden.json"], cwd=here, env={**os.environ, "LOCKED": "1"}).returncode
if failed: raise SystemExit("No score: this memory.py broke a rule or crashed, or the AI couldn't be reached. The error is above.")
kept = os.path.splitext(path)[0] + "-mistakes.md"
shutil.copyfile(os.path.join(here, "mistakes.md"), kept); print("A copy of the mistakes for the viva:", kept)
