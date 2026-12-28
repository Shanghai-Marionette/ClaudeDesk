"""Report the location of the composer without reading the current prompt."""

import sys

try:
    import pyatspi as at
except ImportError:
    sys.exit(0)


def locate():
    for app in at.Registry.getDesktop(0):
        if not app or "claude" not in app.name.lower():
            continue
        send = at.findDescendant(
            app,
            lambda n: n.getRole() == at.ROLE_PUSH_BUTTON
            and n.name
            in ("Send", "Send message", "Stop", "发送", "发送消息", "停止生成")
            and n.getState().contains(at.STATE_SHOWING),
        )
        if not send:
            continue
        for _ in range(5):
            send = send.parent
            x, y, w, h = send.queryComponent().getExtents(at.DESKTOP_COORDS)
            if w > 250 and 40 < h < 550:
                return f"{int(x+w/2)} {y+h}"
    return "-"


for line in sys.stdin:
    try:
        print(locate(), flush=True)
    except Exception:
        print("-", flush=True)
