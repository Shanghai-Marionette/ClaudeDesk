"""Claude Code lifecycle adapter. Does not store prompt, tool inputs or responses."""

import json, time, sys, os
from pathlib import Path


def record(event):
    root = Path(os.getenv("CLAUDE_DESK_STATE", Path.home() / ".claude-desk"))
    root.mkdir(parents=True, exist_ok=True)
    name = event.get("hook_event_name")
    state = {
        "UserPromptSubmit": "busy",
        "PermissionRequest": "wait",
        "PostToolUse": "busy",
        "PostToolUseFailure": "busy",
        "Stop": "idle",
        "StopFailure": "idle",
        "SessionEnd": "idle",
    }.get(name)
    if state:
        p = root / f"event-{os.getpid()}.tmp"
        p.write_text(
            json.dumps(
                {
                    "state": state,
                    "ts": time.time(),
                    "event": name,
                    "tool": str(event.get("tool_name", ""))[:48],
                    "sid": str(event.get("session_id", ""))[:48],
                }
            ),
            encoding="utf-8",
        )
        p.replace(root / "event.json")


if __name__ == "__main__":
    try:
        record(json.load(sys.stdin))
    except Exception:
        pass
