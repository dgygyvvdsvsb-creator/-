"""python3 fbs/audit.py ep18/storyboard/positions.py [--all]

Runs the FBS player checks over every path of an episode's storyboard (the SHOTS list of its positions.py), as the
storyboard would move if it were animated with fbs.Track. Meant to run BEFORE any frame is rendered: a launch from
a standstill or a dead stop costs a minute to fix in the waypoints and a re-render once it is in the video.

Exit code 1 if any MAJOR / CRITICAL issue is found. --all also prints MINOR ones.
"""
import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fbs import Track, checks  # noqa: E402

KEEPERS = ("YOU", "KAI")


def load(path):
    spec = importlib.util.spec_from_file_location("positions_under_audit", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def audit(mod, keepers=KEEPERS):
    issues = []
    for sh in mod.SHOTS:
        if sh.get("dur", 0) <= 0:
            continue
        for name, path in sh["paths"].items():
            if len(path) < 2:
                continue
            tr = Track([(t, x, z) for t, x, z in path], f"shot {sh['id']} {name}")
            issues += checks.check_player(tr, path[0][0], path[-1][0],
                                          role="keeper" if name in keepers else "outfield")
    return issues


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    iss = audit(load(sys.argv[1]))
    show = iss if "--all" in sys.argv else [i for i in iss if i.level != "MINOR"]
    ok = checks.report(show, f"FBS storyboard audit · {sys.argv[1]}")
    minor = sum(i.level == "MINOR" for i in iss)
    if minor and "--all" not in sys.argv:
        print(f"(+ {minor} MINOR, see --all)")
    sys.exit(0 if ok else 1)
