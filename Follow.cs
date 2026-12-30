using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;

// Runs only in the current interactive session. No tray icon or chat access.
class Follow {
    delegate bool Visit(IntPtr window, IntPtr data);
    [StructLayout(LayoutKind.Sequential)]
    struct Rect { public int left, top, right, bottom; }
    [DllImport("user32.dll")] static extern bool EnumWindows(Visit callback, IntPtr data);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr w);
    [DllImport("user32.dll")] static extern bool IsIconic(IntPtr w);
    [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr w, out Rect rect);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr w, out int pid);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)]
    static extern int GetClassName(IntPtr w, StringBuilder text, int size);

    static bool HasDesktop() {
        bool found = false;
        var name = new StringBuilder(128);
        EnumWindows(delegate(IntPtr w, IntPtr unused) {
            if (!IsWindowVisible(w) || GetClassName(w,name,128)==0 ||
                name.ToString()!="Chrome_WidgetWin_1") return true;
            Rect r;
            if (!IsIconic(w) && (!GetWindowRect(w,out r) ||
                r.right-r.left<=300 || r.bottom-r.top<=240)) return true;
            int pid;
            GetWindowThreadProcessId(w,out pid);
            try {
                using (var p=Process.GetProcessById(pid))
                    found=String.Equals(p.ProcessName,"claude",StringComparison.OrdinalIgnoreCase);
            } catch (ArgumentException) {} catch (InvalidOperationException) {}
              catch (System.ComponentModel.Win32Exception) {}
            return !found;
        },IntPtr.Zero);
        return found;
    }
    static int Main(string[] args) {
        if (args.Length==1 && args[0]=="--probe") return HasDesktop()?0:1;
        if (args.Length!=1 || args[0]!="--watch") return 2;
        Environment.SetEnvironmentVariable("PYINSTALLER_RESET_ENVIRONMENT", "1");
        bool first;
        using (var mutex=new Mutex(true,@"Local\ClaudeDesk.Follow",out first)) {
            if (!first) return 0;
            using (var stop=new EventWaitHandle(false,EventResetMode.ManualReset,@"Local\ClaudeDesk.Stop"))
            using (var live=new EventWaitHandle(false,EventResetMode.ManualReset,@"Local\ClaudeDesk.Visible")) {
                stop.Reset();
                var dir=AppDomain.CurrentDomain.BaseDirectory;
                var exe=Path.Combine(dir,"ClaudeDesk.exe");
                Process child=null;
                int absent=0, retry=0;
                try {
                    do {
                        if (HasDesktop()) {
                            absent=0;
                            live.Set();
                            if (child!=null && child.HasExited) {
                                child.Dispose(); child=null;
                            }
                            if (child==null && retry--<=0 && File.Exists(exe)) {
                                retry=10;
                                try {
                                    child=Process.Start(new ProcessStartInfo(exe,"--background --follow") {
                                        WorkingDirectory=dir, UseShellExecute=false });
                                } catch (System.ComponentModel.Win32Exception) {}
                            }
                        } else if (++absent>=4) {
                            live.Reset(); retry=0;
                        }
                    } while (!stop.WaitOne(500));
                } finally {
                    live.Reset();
                    if (child!=null) child.Dispose();
                }
            }
        }
        return 0;
    }
}
