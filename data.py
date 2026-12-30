"""Read-only adapters. Only aggregates and short file/tool names leave the parser."""

import os, sys, json, time, datetime as dt, subprocess, collections, shutil
from pathlib import Path

WIN = sys.platform == "win32"
MAC = sys.platform == "darwin"
HOME = Path.home()
ROOT = Path(__file__).resolve().parent
STATE = Path(os.getenv("CLAUDE_DESK_STATE", HOME / ".claude-desk"))
STATE.mkdir(exist_ok=True, parents=True)
LOCAL = Path(os.getenv("LOCALAPPDATA", HOME))
OLD = LOCAL / "Programs/Claude娘额度挂件/claude-niang"
CAGE = LOCAL / "Programs/Cage/resources/cage.exe"
WORK = HOME / ".local/share/workbench/claude-accounts"


def read(p):
    try:
        return json.loads(p.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def save(p, d):
    t = p.with_suffix(".new")
    t.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    t.replace(p)


def run(args, timeout=15):
    r = subprocess.run(
        args,
        capture_output=True,
        timeout=timeout,
        creationflags=0x08000000 if WIN else 0,
    )
    return json.loads(r.stdout.decode("utf-8-sig"))


def cage_snapshot(q):
    rows = []
    for key, label in [
        ("five_hour", "5 小时"),
        ("seven_day", "每周"),
        ("seven_day_sonnet", "Sonnet 周"),
        ("seven_day_opus", "Opus 周"),
    ]:
        w = q.get(key) or {}
        if isinstance(w.get("used_percentage"), (float, int)):
            rows.append((label, 100 - w["used_percentage"], w.get("resets_at") or 0))
    return (
        "Cage · Claude",
        q.get("observed_at", 0),
        rows,
        "" if rows else "请先在 Cage 账户页刷新用量",
    )


def accounts():
    return sorted(WORK.glob("*/quota.json"))


def desktop_file():
    if WIN:
        return LOCAL / "Claude-Data/claude_pzs8sxrjxfjjc/plan-usage-history.json"
    return (
        HOME
        / ".local/share/desktop-profiles"
        / os.environ.get("DESK_PROFILE", "none")
        / "data/plan-usage-history.json"
    )


def desktop_history():
    samples = read(desktop_file()).get("samples") or []
    s = samples[-1] if samples else {}
    u = s.get("u") or {}
    rows = [
        (n, 100 - u[k], 0)
        for k, n in [("fh", "5 小时"), ("sd", "每周")]
        if type(u.get(k)) in (float, int)
    ]
    return (
        "Claude 桌面端 · 本地采样",
        (s.get("t") or 0) / 1000,
        rows,
        "" if rows else "等待 Claude 桌面端更新用量",
    )


def matched(refresh=False):
    profile = os.getenv("DESK_PROFILE", "")
    link = read(STATE / "link.json")
    if not link:
        link = read(HOME / ".claude-desk/link.json")
    if link.get("profile") != profile:
        return desktop_history()
    acc = link.get("account", "")
    if not acc.isalnum():
        return desktop_history()
    p = WORK / acc / "quota.json"
    snap = read(p)
    note = ""
    if refresh:
        root = Path(link["share"])
        try:
            marker = root / "refresh"
            now = time.time()
            if not marker.exists() or now - marker.stat().st_mtime > 30:
                marker.touch()
            for _ in range(30):
                time.sleep(0.5)
                new = read(p)
                if new.get("observed_at", 0) > snap.get("observed_at", 0):
                    snap = new
                    break
                if (root / "done").exists() and (
                    root / "done"
                ).stat().st_mtime >= marker.stat().st_mtime:
                    snap = read(p)
                    break
            if time.time() - snap.get("observed_at", 0) > 60:
                note = "未收到新采样，保留上次结果"
        except OSError:
            note = "宿主连接不可用，显示本地记录"
    h = desktop_history()
    _, ts, rows, msg = cage_snapshot(snap)
    if h[1] > ts and h[2]:
        return (h[0], h[1], h[2], note)
    return ("Cage · Claude 桌面账号", ts, rows, note or msg)


def refresh_account(acc):
    if not acc:
        return
    payload = json.dumps({"action": "refresh", "id": acc}).encode()
    r = subprocess.run(
        [CAGE, "agent", "call", "claude-accounts.change", "--input", "-"],
        input=payload,
        capture_output=True,
        timeout=45,
        creationflags=0x08000000,
    )
    if json.loads(r.stdout).get("status") != "completed":
        raise RuntimeError("refresh")


def broker():
    if not WIN:
        return
    link = read(STATE / "link.json")
    if not link:
        return
    base = HOME / ".claude-cage-downloads/ClaudeDesk"
    marker = base / "refresh"
    done = base / "done"
    if (
        not marker.is_file()
        or marker.is_symlink()
        or base.is_symlink()
        or base.is_junction()
    ):
        return
    t = marker.stat().st_mtime
    if time.time() - t > 35 or (
        done.exists()
        and (done.stat().st_mtime >= t or time.time() - done.stat().st_mtime < 30)
    ):
        return
    try:
        refresh_account(link["account"])
    finally:
        if not done.is_symlink():
            done.touch()


def quota(source=0, refresh=False):
    if MAC or (WIN and source == 2):
        s = read(STATE / "status.json")
        _, ts, rows, _ = cage_snapshot(
            dict(s.get("quota", {}), observed_at=s.get("ts", 0))
        )
        return (
            "Claude Code · 状态栏",
            ts,
            rows,
            "" if rows else ("请在菜单栏接入 Claude Code 并等待订阅额度采样" if MAC else "等待 Claude Code 返回订阅额度"),
        )
    if not WIN and os.getenv("DESK_PROFILE"):
        if source == 0:
            return matched(refresh)
        source -= 1
    if not WIN:
        files = accounts()
        return cage_snapshot(read(files[min(source, len(files) - 1)]) if files else {})
    if source:
        data = run([CAGE, "agent", "call", "claude-accounts.get"])["data"]
        acc = data.get("accounts") or []
        a = next(
            (x for x in acc if x.get("id") == data.get("default_account")),
            acc[0] if acc else {},
        )
        if refresh and a:
            refresh_account(a["id"])
            current = run([CAGE, "agent", "call", "claude-accounts.get"])["data"][
                "accounts"
            ]
            a = next((x for x in current if x["id"] == a["id"]), a)
        _, stamp, rows, note = cage_snapshot(a.get("quota") or {})
        return (
            "Cage #"
            + str(a.get("number", "—"))
            + " · "
            + str(a.get("plan", "")).upper(),
            stamp,
            rows,
            note,
        )
    d = (
        run(["node", OLD / "runtime/control.mjs", "query"], 115)
        if refresh
        else read(LOCAL / "ClaudeNiang/state/status.json")
    )
    rows = []
    for w in d.get("windows") or []:
        if isinstance(w.get("remaining"), (int, float)):
            rows.append(
                (
                    w.get("label")
                    or w.get("model")
                    or ("5 小时" if w.get("minutes") == 300 else "每周"),
                    w["remaining"],
                    w.get("resetsAt") or 0,
                )
            )
    if not rows and desktop_history()[2]:
        return desktop_history()
    note = (
        ""
        if rows
        else (
            "额度组件未登录，请在观察窗登录"
            if not d.get("loggedIn")
            else "本次未返回额度，请稍后刷新"
        )
    )
    return (
        "Windows · Claude " + (d.get("planLabel") if d.get("planKnown") else ""),
        (d.get("checkedAt") or 0) / 1000,
        rows,
        note,
    )


def num(x):
    return f"{x/1e6:.2f}M" if x >= 1e6 else f"{x/1e3:.1f}k" if x >= 1000 else str(x)


def stamp(t):
    return dt.datetime.fromtimestamp(t).strftime("%m/%d %H:%M") if t else "—"


def reset(t):
    if not t:
        return "暂无重置时间"
    m = int((t - time.time()) / 60)
    return (
        "已到重置时间 · 待刷新"
        if m < 0
        else (
            f"{m//1440}天 {(m//60)%24}时 {m%60}分后重置"
            if m >= 1440
            else f"{m//60}时 {m%60}分后重置"
        )
    )


def parse(p):
    tools = collections.Counter()
    files = collections.Counter()
    skills = set()
    msgs = {}
    composition = collections.Counter()
    state = "idle"
    model = ""
    turns = 0
    when = 0
    last = 0
    turn = 0
    detail = ""
    speed = []
    lastOut = 0
    lastID = ""
    with p.open("rb") as f:
        for raw in f:
            if (
                b'"assistant"' not in raw
                and b'"user"' not in raw
                and b'"system"' not in raw
            ):
                continue
            try:
                d = json.loads(raw)
                k = d.get("type")
                msg = d.get("message") or {}
                if k not in ("user", "assistant", "system"):
                    continue
                ts = dt.datetime.fromisoformat(
                    d["timestamp"].replace("Z", "+00:00")
                ).timestamp()
                when = max(when, ts)
                # Only count visible text lengths, never store prompts or tool output.
                if k == "system":
                    composition["系统事件"] += len(str(d.get("content", "")))
                else:
                    parts = msg.get("content") or []
                    if isinstance(parts, str):
                        parts = [parts]
                    for part in parts:
                        if isinstance(part, str):
                            composition["对话"] += len(part)
                        elif isinstance(part, dict):
                            typ = part.get("type", "")
                            if typ in ("tool_use", "tool_result"):
                                composition["工具"] += len(
                                    str(part.get("content") or part.get("input") or "")
                                )
                            elif typ == "text":
                                composition["对话"] += len(part.get("text") or "")
                if k == "system":
                    if d.get("subtype") in ("turn_duration", "stop_hook_summary"):
                        state = "idle"
                    continue
                if k == "user":
                    if (
                        not d.get("toolUseResult")
                        and not d.get("isMeta")
                        and not (
                            isinstance(msg.get("content"), list)
                            and any(
                                isinstance(x, dict) and x.get("type") == "tool_result"
                                for x in msg["content"]
                            )
                        )
                    ):
                        turns += 1
                        turn = ts
                    last = ts
                    state = "busy"
                    detail = ""
                    continue
                if msg.get("model") in ("<synthetic>", None):
                    continue
                model = msg["model"]
                state = (
                    "idle"
                    if msg.get("stop_reason")
                    in ("end_turn", "stop_sequence", "max_tokens")
                    else "busy"
                )
                for part in msg.get("content", []):
                    if not isinstance(part, dict) or part.get("type") != "tool_use":
                        continue
                    name = part.get("name", "")
                    tools[name] += 1
                    if name in ("AskUserQuestion", "ExitPlanMode"):
                        state = "wait"
                        detail = name
                    inp = part.get("input") or {}
                    fn = Path(str(inp.get("file_path", ""))).name
                    if fn:
                        files[fn] += 1
                    if name == "Skill":
                        skills.add(str(inp.get("skill", ""))[:48])
                    if fn.lower() == "skill.md":
                        skills.add(Path(inp["file_path"]).parent.name)
                u = msg.get("usage") or {}
                if u:
                    vals = [
                        int(u.get(key) or 0)
                        for key in (
                            "input_tokens",
                            "cache_creation_input_tokens",
                            "cache_read_input_tokens",
                            "output_tokens",
                        )
                    ]
                    mid = msg.get("id") or d["uuid"]
                    if mid == lastID and 0.15 < ts - last < 20 and vals[3] > lastOut:
                        speed.append((vals[3] - lastOut) / (ts - last))
                    lastID = mid
                    last = ts
                    lastOut = vals[3]
                    msgs[mid] = (ts, vals, turns)
            except (ValueError, TypeError, KeyError, AttributeError):
                continue
    total = [0] * 4
    days = {}
    steps = []
    context = 0
    current = 0
    for t, v, r in msgs.values():
        date = dt.date.fromtimestamp(t).isoformat()
        day = days.setdefault(date, [0] * 4)
        for i, x in enumerate(v):
            total[i] += x
            day[i] += x
        context = sum(v)
        steps.append((sum(v), t, r, v[3]))
        if r == turns:
            current += sum(v)
    return dict(
        speed=round(sorted(speed)[len(speed) // 2], 1) if speed else None,
        composition=dict(composition),
        id=p.stem,
        project=p.parent.name[-40:],
        time=when,
        state=state,
        detail=detail,
        turns=turns,
        model=model,
        total=total,
        context=context,
        days=days,
        steps=sorted(steps, reverse=True)[:5],
        tools=tools.most_common(15),
        files=files.most_common(10),
        skills=sorted(skills),
        current=current,
        count=len(msgs),
    )


def scan(cache):
    roots = [HOME / ".claude/projects"]
    if not MAC:
        roots += list(WORK.glob("*/config/projects"))
    if os.getenv("CLAUDE_CONFIG_DIR"):
        roots.append(Path(os.environ["CLAUDE_CONFIG_DIR"]) / "projects")
    paths = set()
    for base in roots:
        if base.exists():
            paths.update(base.glob("*/*.jsonl"))
    for p in sorted(paths, key=lambda x: x.stat().st_mtime, reverse=True):
        try:
            key = p.stat().st_mtime_ns
            if p not in cache or cache[p][0] != key:
                cache[p] = (key, parse(p))
        except OSError:
            pass
    rows = sorted(
        [cache[p][1] for p in paths if p in cache and cache[p][1]["count"]],
        key=lambda x: x["time"],
        reverse=True,
    )
    days = {}
    for row in rows:
        for day, v in row["days"].items():
            a = days.setdefault(day, [0] * 4)
            for i, n in enumerate(v):
                a[i] += n
    return rows, days


if __name__ == "__main__":
    if not (WIN or MAC) and not os.getenv("DESK_PROFILE") and "--cage" not in sys.argv:
        link = read(STATE / "link.json")
        if link.get("profile"):
            os.environ["DESK_PROFILE"] = link["profile"]
    q = quota(
        2 if "--code" in sys.argv else int(WIN and "--cage" in sys.argv),
        "--refresh" in sys.argv,
    )
    r, d = scan({})
    print(
        json.dumps(
            dict(
                source=q[0],
                observed=stamp(q[1]),
                remaining=q[2],
                note=q[3],
                sessions=len(r),
                days=len(d),
                today=d.get(str(dt.date.today()), [0] * 4),
            ),
            ensure_ascii=False,
        )
    )
