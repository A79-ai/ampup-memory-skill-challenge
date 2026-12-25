"""For faculty. Grades one team's memory.py on the hidden exam, from your own clean copy of this folder.

    python grade.py path/to/their/memory.py

Student code runs in Docker with no network, no files and no key. The hidden exam uses task families that students don't
practise on: the same memory.py learns from those families' practice runs, then faces their exam tasks."""
import os, subprocess, sys

if len(sys.argv) != 2: raise SystemExit(__doc__)
here, path = os.path.dirname(os.path.abspath(__file__)), os.path.abspath(sys.argv[1])
if not os.path.exists(os.path.join(here, "practice_hidden.json")): raise SystemExit("practice_hidden.json is missing. It comes with the faculty copy.")
sys.exit(subprocess.run([sys.executable, "score.py", "--hidden", path], cwd=here, env={**os.environ, "LOCKED": "1", "MEMORY_PY": path}).returncode)
