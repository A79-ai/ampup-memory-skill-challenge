#!/bin/sh
# Gets the corrected SkillEvolBench tasks at a fixed version, and the Python packages.
set -e
cd "$(dirname "$0")"
VERSION=fcdfd51117de33375417d1e4c3085c9136a9490b
if [ ! -d tasks ]; then
  curl -fsSL "https://github.com/A79-ai/skillevolbench-2.0/archive/$VERSION.tar.gz" | tar xzm  # m: dated today, so a clean-up of old files leaves them alone
  mv "skillevolbench-2.0-$VERSION/benchmark/tasks" tasks
  rm -rf "skillevolbench-2.0-$VERSION"
fi
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
echo "Ready. Next: source .venv/bin/activate"
