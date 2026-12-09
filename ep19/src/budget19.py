"""EP19 · duration plan and render budget (rules/EPISODE_DURATION_AND_RENDER_BUDGET.md).

  python3 ep19/src/budget19.py plan scenes.json          duration table: each scene + total vs 60–70 target, 75 max
  python3 ep19/src/budget19.py plan --ep18               the same table for EP18 (from ep18.SCENES), as an example
  python3 ep19/src/budget19.py render "<reason>" --checks "positions,fbs,check_cams" [--file out.mp4]
                                                         records a FULL render; refuses the 6th without --override
  python3 ep19/src/budget19.py status                    renders used / left

scenes.json: [["s01 hook", 3.2], ["s02 ...", 4.0], ...]  (seconds, including pauses, transitions and the end card)
In code: budget19.plan([(name, seconds), ...]) -> (rows, total, verdict); budget19.start_render(reason, checks).
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "../RENDER_LOG.json")
MAX_S, TARGET, SHORT = 75.0, (60.0, 70.0), 55.0
LIMIT = 5
PURPOSE = {1: "first assembly and check", 2: "main fixes", 3: "improved version", 4: "final build",
           5: "reserve for critical fixes"}


def verdict(total):
    if total > MAX_S:
        return "TOO LONG: over the 75 s hard maximum (needs the user's permission)"
    if total > TARGET[1]:
        return "ABOVE TARGET: 70–75 s is allowed, 60–70 s is the target"
    if total >= TARGET[0]:
        return "OK: inside the 60–70 s target"
    if total >= SHORT:
        return "OK if every beat is told: 55–60 s (do not stretch)"
    return "SHORT: under 55 s, check nothing important is missing"


def plan(scenes):
    rows, t = [], 0.0
    for name, dur in scenes:
        rows.append((name, float(dur), t))
        t += float(dur)
    return rows, t, verdict(t)


def print_plan(scenes):
    rows, total, v = plan(scenes)
    print(f"{'scene':34s} {'dur':>6s} {'starts':>7s}")
    for name, dur, t in rows:
        print(f"{name[:34]:34s} {dur:6.2f} {t:7.2f}")
    print(f"{'TOTAL':34s} {total:6.2f}\n{v}")
    return total


def _load():
    if os.path.exists(LOG):
        with open(LOG) as f:
            return json.load(f)
    return {"limit": LIMIT, "renders": []}


def status():
    log = _load()
    n = len(log["renders"])
    return n, max(0, log.get("limit", LIMIT) - n), log


def start_render(reason, checks, file=None, override=None):
    """call BEFORE a full render: records it, or raises if the budget is spent and no override is given"""
    used, left, log = status()
    k = used + 1
    if left <= 0 and not override:
        raise SystemExit(f"render budget spent: {used} of {log.get('limit', LIMIT)} full renders used. "
                         f"A further render needs the user's permission (--override \"<who/why>\").")
    if not checks:
        raise SystemExit("run the available checks first and list them (--checks ...)")
    log["renders"].append({"n": k, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "reason": reason,
                           "planned_purpose": PURPOSE.get(k, "over budget"), "checks": checks, "file": file,
                           "override": override})
    with open(LOG, "w") as f:
        json.dump(log, f, indent=1, ensure_ascii=False)
    return k


def _ep18_scenes():
    import contextlib
    import io
    sys.path.insert(0, os.path.join(HERE, "../../ep18/src"))
    with contextlib.redirect_stdout(io.StringIO()):
        import ep18
    return [(fn.__name__, T) for _, T, fn in ep18.SCENES]


def main(argv):
    if not argv or argv[0] not in ("plan", "render", "status"):
        print(__doc__)
        return 1
    if argv[0] == "plan":
        scenes = _ep18_scenes() if "--ep18" in argv else json.load(open(argv[1]))
        total = print_plan(scenes)
        return 1 if total > MAX_S else 0
    if argv[0] == "status":
        used, left, log = status()
        print(f"full renders used {used} of {log.get('limit', LIMIT)}, left {left}")
        for r in log["renders"]:
            print(f"  #{r['n']} {r['time']}  {r['reason']}  (checks: {r['checks']})")
        return 0
    reason = argv[1] if len(argv) > 1 else ""
    opt = {a: argv[i + 1] for i, a in enumerate(argv[:-1]) if a.startswith("--")}
    k = start_render(reason, opt.get("--checks", ""), opt.get("--file"), opt.get("--override"))
    print(f"full render #{k} recorded ({PURPOSE.get(k, 'over budget, by permission')})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
