"""Keep OrcaTerm's existing command and forward its input unchanged."""

import json, sys, time, subprocess, os
from pathlib import Path


def capture(data):
    home = Path(os.getenv("CLAUDE_DESK_STATE", Path.home() / ".claude-desk"))
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    c = data.get("context_window") or {}
    q = {}
    for k in ("five_hour", "seven_day"):
        a = (data.get("rate_limits") or {}).get(k) or {}
        if isinstance(a.get("used_percentage"), (int, float)):
            q[k] = {f: a[f] for f in ("used_percentage", "resets_at") if f in a}
    info = dict(
        ts=time.time(),
        sid=data.get("session_id"),
        limit=c.get("context_window_size"),
        pct=c.get("used_percentage"),
        quota=q,
    )
    tmp = home / f"status-{os.getpid()}.tmp"
    tmp.write_text(json.dumps(info), encoding="utf-8")
    tmp.replace(home / "status.json")


def run_status():
    buf = sys.stdin.buffer.read()
    try:
        capture(json.loads(buf))
    except Exception:
        pass
    if len(sys.argv) > 1:
        sys.exit(subprocess.run(sys.argv[1:], input=buf).returncode)
    else:
        try:
            d = json.loads(buf)
            pct = (d.get("context_window") or {}).get("used_percentage")
            if pct is not None:
                print(f"Claude · 上下文 {pct}%")
        except Exception:
            pass


if __name__ == "__main__":
    run_status()
