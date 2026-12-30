import ctypes as C, sys, os, subprocess, re
from ctypes import wintypes as W
from functools import lru_cache

active_handle = 0
if sys.platform == "win32":
    u = C.windll.user32

    @lru_cache(64)
    def proc(pid):
        k = C.windll.kernel32
        k.OpenProcess.restype = W.HANDLE
        h = k.OpenProcess(4096, False, pid)
        if not h:
            return ""
        b = C.create_unicode_buffer(1024)
        n = W.DWORD(1024)
        try:
            if k.QueryFullProcessImageNameW(W.HANDLE(h), 0, b, C.byref(n)):
                return os.path.basename(b.value).lower()
            return ""
        finally:
            k.CloseHandle(W.HANDLE(h))

    def host():
        rects = []
        front = u.GetForegroundWindow()

        def visit(h, _):
            if not u.IsWindowVisible(h) or u.IsIconic(h):
                return 1
            b = C.create_unicode_buffer(256)
            u.GetClassNameW(h, b, 256)
            if b.value != "Chrome_WidgetWin_1":
                return 1
            pid = W.DWORD()
            u.GetWindowThreadProcessId(h, C.byref(pid))
            if proc(pid.value) != "claude.exe":
                return 1
            r = W.RECT()
            C.windll.dwmapi.DwmGetWindowAttribute(h, 9, C.byref(r), 16)
            if r.right - r.left > 300 and r.bottom - r.top > 240:
                rects.append(
                    (
                        h == front,
                        (r.right - r.left) * (r.bottom - r.top),
                        h,
                        (r.left, r.top, r.right - r.left, r.bottom - r.top),
                    )
                )
            return 1

        u.EnumWindows(C.WINFUNCTYPE(C.c_int, W.HWND, W.LPARAM)(visit), 0)
        if not rects:
            return None
        global active_handle
        active, _, h, r = max(rects)
        active_handle = h
        pid = W.DWORD()
        u.GetWindowThreadProcessId(front, C.byref(pid))
        return r, active or pid.value == os.getpid() or proc(pid.value) == "claude.exe"

elif sys.platform == "darwin":
    from macos import host

else:

    def host():
        try:
            s = subprocess.check_output(
                [
                    "xdotool",
                    "search",
                    "--onlyvisible",
                    "--class",
                    "^(com[.]anthropic[.])?claude(-desktop)?$",
                    "getwindowgeometry",
                    "--shell",
                    "%@",
                ],
                timeout=2,
                stderr=subprocess.DEVNULL,
            ).decode()
            geom = [
                tuple(map(int, m))
                for m in re.findall(
                    r"X=(-?\d+)\nY=(-?\d+)\nWIDTH=(\d+)\nHEIGHT=(\d+)", s
                )
            ]
            if geom and max(r[2] for r in geom) > 300:
                return max(geom, key=lambda r: r[2] * r[3]), True
        except Exception:
            pass
        return None


if __name__ == "__main__":
    print(host())
