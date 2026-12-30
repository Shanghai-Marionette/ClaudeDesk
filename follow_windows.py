"""Windows only. Install a per-user watcher without touching Claude itself."""
import ctypes as c
import filecmp, os, shutil, subprocess, sys
from pathlib import Path
from ctypes import wintypes as w

kernel = c.WinDLL("kernel32", use_last_error=True)
kernel.OpenEventW.argtypes = (w.DWORD, w.BOOL, w.LPCWSTR)
kernel.OpenEventW.restype = w.HANDLE
kernel.WaitForSingleObject.argtypes = (w.HANDLE, w.DWORD)
kernel.SetEvent.argtypes = kernel.CloseHandle.argtypes = (w.HANDLE,)


def event(name, signal=False):
    handle = kernel.OpenEventW(2 if signal else 0x100000, False, "Local\\ClaudeDesk." + name)
    if not handle:
        return False
    try:
        return bool(kernel.SetEvent(handle)) if signal else kernel.WaitForSingleObject(handle, 0) == 0
    finally:
        kernel.CloseHandle(handle)


def setup(root, remove=False):
    dest = Path(os.environ["LOCALAPPDATA"]) / "Programs/ClaudeDesk"
    dest.mkdir(parents=True, exist_ok=True)
    exe = dest / "ClaudeDesk.exe"
    watcher = dest / "ClaudeDesk-Follow.exe"
    if not remove:
        if not getattr(sys, "frozen", False):
            raise RuntimeError("Use the packaged executable")
        src = Path(sys.executable)
        if not exe.exists() or not src.samefile(exe):
            if not exe.exists() or not filecmp.cmp(src, exe, shallow=False):
                tmp = dest / ("update-%d.tmp" % os.getpid())
                try:
                    shutil.copyfile(src, tmp)
                    tmp.replace(exe)
                finally:
                    tmp.unlink(missing_ok=True)
        if not watcher.exists() or not filecmp.cmp(root / watcher.name, watcher, shallow=False):
            shutil.copyfile(root / watcher.name, watcher)
    script = r"""
$ErrorActionPreference='Stop'
$dir=Join-Path $env:LOCALAPPDATA 'Programs\ClaudeDesk'
$watch=Join-Path $dir 'ClaudeDesk-Follow.exe'
$path=Join-Path ([Environment]::GetFolderPath('Startup')) 'Claude Desk.lnk'
$lnk=(New-Object -ComObject WScript.Shell).CreateShortcut($path)
if($env:DESK_ACTION -eq 'remove'){
    if($lnk.TargetPath -eq $watch){Remove-Item -LiteralPath $path}
}else{
    if((Test-Path -LiteralPath $path) -and $lnk.TargetPath -ne $watch){
        if($lnk.TargetPath -ne (Join-Path $dir 'ClaudeDesk.exe')){throw 'Unrelated startup shortcut'}
        Copy-Item -LiteralPath $path -Destination (Join-Path $dir 'previous-startup.lnk') -Force
    }
    $lnk.TargetPath=$watch
    $lnk.WorkingDirectory=$dir
    $lnk.Arguments='--watch'
    $lnk.Save()
}
"""
    ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    subprocess.run([str(ps), "-NoProfile", "-NonInteractive", "-Command", script],
                   env=dict(os.environ, DESK_ACTION="remove" if remove else "install"),
                   creationflags=subprocess.CREATE_NO_WINDOW, check=True)
    if remove:
        event("Stop", True)
    else:
        subprocess.Popen([str(watcher), "--watch"], cwd=dest, env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1"))
