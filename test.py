import os, subprocess, sys
from pathlib import Path

os.environ["CLAUDE_DESK_STATE"] = str(Path.home() / ".claude-desk-test")
sys.exit(subprocess.call([sys.executable, "main.py", "--test"]))
