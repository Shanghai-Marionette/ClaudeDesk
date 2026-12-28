from data import *
import shlex


def config(p, remove):
    if p.is_symlink():
        return
    p.parent.mkdir(exist_ok=True, parents=True)
    d = json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}
    backup = p.with_name("settings.before-claude-desk.json")
    if p.exists() and not backup.exists() and not remove:
        shutil.copy2(p, backup)
    cmd = (
        subprocess.list2cmdline(
            [Path(sys.executable).as_posix(), (ROOT / "event.py").as_posix()]
        )
        if WIN
        else shlex.join([sys.executable, str(ROOT / "event.py")])
    )
    hooks = d.setdefault("hooks", {})
    for event in [
        "UserPromptSubmit",
        "PermissionRequest",
        "PostToolUse",
        "PostToolUseFailure",
        "Stop",
        "StopFailure",
        "SessionEnd",
    ]:
        a = hooks.get(event, [])
        old = [
            r for r in a if not any(h.get("command") == cmd for h in r.get("hooks", []))
        ]
        if not remove:
            old.append(
                {
                    "matcher": "",
                    "hooks": [
                        {"type": "command", "command": cmd, "timeout": 3, "async": True}
                    ],
                }
            )
        if old:
            hooks[event] = old
        else:
            hooks.pop(event, None)
    if not hooks:
        d.pop("hooks", None)
    if WIN:
        orca = HOME / ".orcaterm/agent-hooks/current/claude_statusline.js"
        line = d.get("statusLine", {})
        old = 'node "' + str(orca) + '"'
        wrapper = subprocess.list2cmdline(
            [
                Path(sys.executable).as_posix(),
                (ROOT / "status.py").as_posix(),
                "node",
                orca.as_posix(),
            ]
        )
        if not remove and line.get("command") == old and orca.exists():
            line["command"] = wrapper
        if remove and line.get("command") == wrapper:
            line["command"] = old
    else:
        wrapper = shlex.join([sys.executable, str(ROOT / "status.py")])
        if remove and d.get("statusLine", {}).get("command") == wrapper:
            d.pop("statusLine")
        elif not remove and not d.get("statusLine"):
            d["statusLine"] = {"type": "command", "command": wrapper}
    if remove and not d and not backup.exists() and p.exists():
        p.unlink()
    else:
        save(p, d)


if __name__ == "__main__":
    for p in (
        [HOME / ".claude/settings.json"]
        if WIN
        else [f.parent / "config/settings.json" for f in accounts()]
    ):
        config(p, "--remove" in sys.argv)
