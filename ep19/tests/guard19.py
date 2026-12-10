"""Guard for the EP19 integration: since the rollback point (tag fbs-before-ep19 = commit 5bc0b20) nothing of
EP01–EP18 changed (code, storyboard, outputs), nor the shared engine (ep6/src/style.py, persp.py) or the hero
code (cine.py). Allowed: ep19/, fbs/, rules/, the guides.  Run: python3 ep19/tests/guard19.py"""
import os
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
BASE = "5bc0b20"
ALLOWED = ("ep19/", "fbs/", "rules/")
GUIDES = ("FOOTBALL_BEHAVIOR_SYSTEM.md", "STORY_STATE.md", "CINEMA_GUIDE.md",
          "ep18/PUBLISH.md")              # the publication log (links added after EP18 went out), not code or output


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True).stdout.split()


changed = git("diff", "--name-only", BASE, "--") + git("ls-files", "--others", "--exclude-standard")
outside = sorted({f for f in changed if not (f.startswith(ALLOWED) or f in GUIDES)})
users = [u for u in subprocess.run(["grep", "-rl", "--include=*.py", "-e", "import fbs", "-e", "from fbs", REPO],
                                    capture_output=True, text=True).stdout.split()
         if "/fbs/" not in u and "/ep19/" not in u]
ok = not outside and not users
print(("OK" if not outside else "FAIL") + f"  files outside ep19/, fbs/, rules/, guides changed since {BASE}: {outside or 'none'}")
print(("OK" if not users else "FAIL") + f"  episodes EP01–EP18 importing fbs: {users or 'none'}")
sys.exit(0 if ok else 1)
