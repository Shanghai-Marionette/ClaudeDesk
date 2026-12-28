from pathlib import Path
import subprocess, os, tarfile, io, sys

root = Path(__file__).resolve().parent
cli = Path(os.environ["LOCALAPPDATA"]) / "Programs/Cage/resources/cage.exe"
subprocess.run([sys.executable, root / "link-cage.py"], check=True)
b = io.BytesIO()
with tarfile.open(fileobj=b, mode="w:gz") as t:
    for name in """composer.py
data.py
event.py
hooks.py
host.py
install-cage.py
lettering.py
link-cage.py
main.py
status.py
test.py
ui.py
verify.py
cage.sh
install-linux.sh
start-electron.sh
start.sh
LICENSE-art
LICENSE-claude
LICENSE-observer
electron/bridge.py
electron/fixture.html
electron/index.js
electron/package-lock.json
electron/package.json
electron/preload.js
assets/claude.png
assets/dialogue.json
assets/press.wav
assets/release.wav""".splitlines():
        p = root / name
        if p.is_symlink() or not p.is_file(): raise ValueError(name)
        t.add(p, arcname=name, recursive=False)

def guest(cmd, buf=None):
    subprocess.run(
        [cli, "run", "--workdir", "/tmp", "sh", "-lc", cmd], input=buf, check=True
    )


guest(
    "set -e; mkdir -p ~/.local/share/ClaudeDesk; cd ~/.local/share/ClaudeDesk; tar xzf -; chmod +x *.sh",
    b.getvalue(),
)
guest("cd ~/.local/share/ClaudeDesk; ./install-linux.sh cage")
