import shlex, subprocess, json, os
from pathlib import Path

home = Path.home()
cli = Path(os.environ["LOCALAPPDATA"]) / "Programs/Cage/resources/cage.exe"
a = json.loads(subprocess.check_output([cli, "agent", "call", "claude-accounts.get"]))[
    "data"
]["accounts"]
if len(a) != 1: raise SystemExit("Expected one Cage account")
acc = a[0]["id"]
profile = a[0]["desktop_instance_id"]
if not all(isinstance(x,str) and x.isalnum() for x in (acc,profile)): raise SystemExit("Invalid Cage profile")
share = home / ".claude-cage-downloads/ClaudeDesk"
share.mkdir(exist_ok=True)
(home / ".claude-desk").mkdir(exist_ok=True)
link = dict(
    profile=profile,
    account=acc,
    share="/c/Users/" + home.name + "/.claude-cage-downloads/ClaudeDesk",
)
buf = json.dumps(link).encode()
subprocess.run(
    [
        cli,
        "run",
        "--workdir",
        "/tmp",
        "sh",
        "-lc",
        f'test -d ~/.local/share/desktop-profiles/{profile} && test -f ~/.local/share/workbench/claude-accounts/{acc}/quota.json && test -d {shlex.quote(link["share"])} && mkdir -p ~/.claude-desk && cat > ~/.claude-desk/link.json',
    ],
    input=buf,
    check=True,
)
(home / ".claude-desk/link.json").write_bytes(buf)
