const { app, BrowserWindow, ipcMain } = require("electron");
const fs = require("node:fs"),
  path = require("node:path"),
  cp = require("node:child_process");
const test = process.argv.includes("--desk-test");
if (test) app.disableHardwareAcceleration();
const assets = path.join(__dirname, "..", "assets");
const home = path.join(
  app.getPath("appData"),
  test ? "ClaudeDesk-Test" : "ClaudeDesk-Shell",
);
fs.mkdirSync(home, { recursive: true });
app.setPath("userData", home);
const prefs = path.join(home, "display.json");
let cfg = { edge: "right", f: 1, size: 126, volume: 0.4, source: 0 };
try {
  Object.assign(cfg, JSON.parse(fs.readFileSync(prefs)));
} catch {}
let win, worker, request, timeout;
const allowed = (url) => {
  try {
    return (
      new URL(url).origin === "https://claude.ai" ||
      (test && url.startsWith("file:"))
    );
  } catch {
    return false;
  }
};
function safe(channel, fn) {
  ipcMain.handle(channel, (e, ...args) => {
    if (
      e.sender !== win.webContents ||
      e.senderFrame !== win.webContents.mainFrame ||
      !allowed(e.senderFrame.url)
    )
      throw Error("Origin");
    return fn(...args);
  });
}
function finish(value) {
  if (request) request(value);
  request = null;
  clearTimeout(timeout);
}
function load(refresh) {
  if (request) return null;
  if (!worker) {
    const helper=path.join(__dirname,"desk-data.exe")
    const packed=process.platform==="win32" && fs.existsSync(helper)
    const proc = cp.spawn(
      packed?helper:(process.platform === "win32" ? "python" : (process.env.CLAUDEDESK_PYTHON || "python3")),
      packed?[]:["-u", path.join(__dirname, "bridge.py")],
      { windowsHide: true, stdio: ["pipe", "pipe", "ignore"] },
    );
    worker = proc;
    require("node:readline")
      .createInterface({ input: proc.stdout })
      .on("line", (line) => {
        if (worker !== proc) return;
        try {
          finish(JSON.parse(line));
        } catch {
          finish({ error: "无法读取本地统计" });
        }
      });
    const ended = () => {
      if (proc === worker) {
        worker = null;
        finish({ error: "请检查 Python 环境" });
      }
    };
    proc.on("error", ended);
    proc.once("exit", ended);
    proc.stdin.on("error", ended);
  }
  return new Promise((resolve) => {
    request = resolve;
    timeout = setTimeout(() => {
      worker?.kill();
      finish({ error: "读取超时" });
    }, 120000);
    worker.stdin.write(
      JSON.stringify({ source: cfg.source, refresh: refresh === true }) + "\n",
    );
  });
}
app.whenReady().then(async () => {
  win = new BrowserWindow({
    width: 1180,
    height: 820,
    minWidth: 640,
    minHeight: 550,
    show: !test,
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      offscreen: test,
      backgroundThrottling: !test,
    },
  });
  win.webContents.setWindowOpenHandler(() => ({ action: "deny" }));
  safe("init", () => ({
    cfg,
    test,
    mac: process.platform === "darwin",
    dialogue: JSON.parse(fs.readFileSync(path.join(assets,"dialogue.json"),"utf8")),
    assets: ["claude.png", "press.wav", "release.wav"].map((n) =>
      fs.readFileSync(path.join(assets, n)),
    ),
  }));
  safe("data", load);
  safe("save", (v) => {
    if (!test) {
      cfg = v;
      fs.writeFileSync(prefs, JSON.stringify(cfg));
    }
  });
  if (test) {
    win.webContents.on("console-message", (e) =>
      console.log(e.message, e.lineNumber),
    );
    safe("results", async (result) => {
      console.log(JSON.stringify(result));
      const png = await win.webContents.capturePage().catch((error) => {
        console.error(error.message);
        app.exit(3);
      });
      if (!png || png.isEmpty()) return app.exit(3);
      fs.writeFileSync(path.join(home, "proof.png"), png.toPNG());
      app.exit(result.pass ? 0 : 1);
    });
    setTimeout(() => app.exit(2), 45000);
    await win.loadFile(path.join(__dirname, "fixture.html"));
  } else
    await win
      .loadURL("https://claude.ai/new")
      .catch(() =>
        require("electron").dialog.showErrorBox(
          "Claude Desk",
          "无法打开 claude.ai，请检查网络连接。",
        ),
      );
});
app.on("window-all-closed", () => app.quit());
app.on("will-quit", () => worker?.kill());
