"""macOS integration. Keep native imports lazy so the rules are testable anywhere."""
import json
import os
import shlex
import sys
import tempfile
from pathlib import Path


def select_window(windows, foreground, own_pid):
    """Quartz lists windows front-to-back, in logical screen points, not pixels."""
    for window in windows or ():
        if window.get("kCGWindowOwnerName") != "Claude":
            continue
        if window.get("kCGWindowLayer", 0) or not window.get("kCGWindowIsOnscreen", True):
            continue
        if window.get("kCGWindowAlpha", 1) <= 0:
            continue
        try:
            bounds = window["kCGWindowBounds"]
            x, y, w, h = (round(bounds[key]) for key in ("X", "Y", "Width", "Height"))
            owner = int(window["kCGWindowOwnerPID"])
        except (TypeError, ValueError, KeyError):
            continue
        if w > 300 and h > 240:
            return (x, y, w, h), foreground in (owner, own_pid)
    return None


def host():
    import objc
    import Quartz
    from AppKit import NSWorkspace

    with objc.autorelease_pool():
        active = NSWorkspace.sharedWorkspace().frontmostApplication()
        front = active.processIdentifier() if active is not None else 0
        flags = Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements
        windows = Quartz.CGWindowListCopyWindowInfo(flags, Quartz.kCGNullWindowID)
        return select_window(windows, front, os.getpid())


def status_command():
    if getattr(sys, "frozen", False):
        return shlex.join([sys.executable, "--mac-status"])
    return shlex.join([sys.executable, str(Path(__file__).with_name("status.py").resolve())])


def configure(path, command, remove=False):
    """Change only our own status line. Never take over an existing command."""
    if path.is_symlink():
        raise ValueError("设置文件为符号链接，请手动配置。")
    original = path.read_bytes() if path.exists() else None
    obj = json.loads(original.decode("utf-8-sig")) if original is not None else {}
    if not isinstance(obj, dict):
        raise ValueError("设置格式无效，未修改。")
    ours = {"type": "command", "command": command}
    if remove:
        if obj.get("statusLine") != ours:
            return "没有找到当前安装设置的状态栏，未改动。"
        del obj["statusLine"]
    elif obj.get("statusLine") == ours:
        return "已接入。请在 Claude Code 中继续对话以刷新采样。"
    elif "statusLine" in obj:
        raise ValueError("已有自定义状态栏，已保留。请按 README 中的说明手动接入。")
    else:
        obj["statusLine"] = ours
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if original is not None:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix="before-claudedesk-", suffix=".bak", delete=False) as bak:
            bak.write(original)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        tmp.write((json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode())
    try:
        if (path.read_bytes() if path.exists() else None) != original:
            raise ValueError("设置已被其他程序更新，本次写入已取消。")
        os.replace(tmp.name, path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    return ("已断开。" if remove else "已接入。") + "请重新打开 Claude Code。"


def install_menu(app, pet):
    from PySide6.QtGui import QIcon
    from PySide6.QtWidgets import QMenu, QMessageBox, QSystemTrayIcon

    def connect_status(remove=False):
        path = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home()/".claude") / "settings.json"
        verb = "移除本程序设置的状态栏" if remove else "添加本地状态栏，保存会话标识、上下文及额度快照"
        message = f"将为 Claude Code {verb}。已有设置会先备份。\n{path}\n继续吗？"
        if QMessageBox.question(pet.panel, "ClaudeDesk", message,
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            note = configure(path, status_command(), remove)
        except (ValueError, OSError) as exc:
            QMessageBox.warning(pet.panel, "ClaudeDesk", str(exc))
        else:
            QMessageBox.information(pet.panel, "ClaudeDesk", note)

    app.setApplicationName("ClaudeDesk")
    app.setQuitOnLastWindowClosed(False)
    pet.tray = QSystemTrayIcon(QIcon(pet.frames[0]), pet)
    pet.menu = QMenu()
    for name, callback in [
        ("打开观察窗", lambda: pet.open(0)),
        ("设置", lambda: pet.open(3)),
        ("接入 Claude Code 额度…", lambda: connect_status(False)),
        ("断开额度采样…", lambda: connect_status(True)),
        ("退出 ClaudeDesk", app.quit),
    ]:
        pet.menu.addAction(name).triggered.connect(callback)
    pet.tray.setContextMenu(pet.menu)
    pet.tray.setToolTip("ClaudeDesk")
    pet.tray.show()
    if not QSystemTrayIcon.isSystemTrayAvailable():
        pet.open(0)

def smoke_test(pet_class):
    """Run the packaged app with synthetic data. No Claude login needed."""
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QFont

    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    app.setFont(QFont("PingFang SC", 13))
    # Only this test process sees the fake window and empty session list.
    pet_class.poll = pet_class.probe = pet_class.activityCheck = lambda self: None
    pet = pet_class()
    install_menu(app, pet)
    pet.cfg.update(desktop=False, notify=False, source=0, edge="right")
    host()  # Ensure native frameworks were packaged, even without a Claude session.
    rect = app.primaryScreen().availableGeometry()
    test_bounds = (rect.x(), rect.y(), min(900, rect.width()), min(680, rect.height()))
    pet.panel.hide()
    pet.relocate((test_bounds, True))
    assert pet.isVisible() and pet.area.width() == test_bounds[2]
    assert len(pet.frames) == 6 and all(not img.isNull() for img in pet.frames)
    pet.q = ("Demo", 0, [("5 小时", 76, 0), ("每周", 51, 0)], "")
    pet.quotaPop()
    assert pet.pop.isVisible()
    pet.message("让我先把问题理清楚，再陪你拆成小步骤。", 5)
    pet.open(0)
    assert pet.panel.isVisible()
    assert pet.panel.source.currentText() == "Claude Code · 状态栏"
    pet.panel.hide()
    pet.hideBubble()
    pet.relocate(None)
    assert not pet.isVisible()
    QTimer.singleShot(350, app.quit)
    code = app.exec()
    if code == 0 and os.environ.get("CLAUDE_DESK_STATE"):
        (Path(os.environ["CLAUDE_DESK_STATE"]) / "smoke-ok").write_text("passed")
    return code
