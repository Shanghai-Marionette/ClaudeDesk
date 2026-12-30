import sys, json, os, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from data import *

if not (WIN or MAC) and not os.getenv("DESK_PROFILE"):
    link = read(STATE / "link.json")
    if link.get("profile"):
        os.environ["DESK_PROFILE"] = link["profile"]
cache = {}
for line in sys.stdin:
    try:
        query = json.loads(line)
        src = int(query.get("source", 0))
        if src == 2 and not (WIN or MAC):
            s = read(STATE / "status.json")
            _, ts, w, n = cage_snapshot(
                dict(s.get("quota", {}), observed_at=s.get("ts", 0))
            )
            q = ["Claude Code", ts, w, n]
        else:
            q = quota(src, query.get("refresh", False))
        rows, days = scan(cache)
        status = read(STATE / "status.json")
        pref = read(STATE / "prefs.json")
        # Redact a copy. scan() reuses cached session dictionaries on later refreshes.
        rows = [row.copy() for row in rows[:50]]
        for r in rows:
            cap = pref.get("limit") or (
                status.get("limit") if status.get("sid") == r.get("id") else 0
            )
            r["cap"] = cap if cap and cap >= r["context"] else None
            for field in ["project", "id", "files", "skills", "days"]:
                r.pop(field, None)
        print(
            json.dumps(
                dict(
                    q=q,
                    rows=rows,
                    days=days,
                    event=(
                        read(STATE / "event.json").get("state")
                        if time.time() - read(STATE / "event.json").get("ts", 0) < 180
                        else None
                    ),
                )
            ),
            flush=True,
        )
    except Exception:
        print(json.dumps(dict(error="数据源暂不可用")), flush=True)
