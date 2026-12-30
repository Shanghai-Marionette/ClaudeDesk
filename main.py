import sys

if __name__ == "__main__" and sys.platform == "darwin" and "--mac-status" in sys.argv:
    from status import run_status
    sys.argv.remove("--mac-status")
    run_status()
    sys.exit(0)

from ui import *
from concurrent.futures import ThreadPoolExecutor


class Sparks(QWidget):
    def __init__(self):
        super().__init__(
            None,
            Qt.Tool
            | Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.WindowTransparentForInput
            | Qt.WindowDoesNotAcceptFocus,
        )
        if not (WIN or MAC):
            self.setWindowFlag(Qt.BypassWindowManagerHint, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_TranslucentBackground, WIN or MAC)
        self.resize(260, 240)
        self.bits = []

    def burst(self, point, combo):
        now = time.monotonic()
        if not self.isVisible():
            self.move(point - QPoint(130, 160))
        x, y = (point - self.pos()).toTuple()
        for i, g in enumerate("✦♥★♪♥✦" if combo else "♥✦★"):
            self.bits.append(
                (
                    now,
                    x + random.uniform(-18, 18),
                    y - random.uniform(4, 18),
                    random.uniform(-38, 38),
                    g,
                    random.choice(["#e36732", "#ff9b35", "#f46c74", "#edac35"]),
                )
            )
        self.bits = self.bits[-24:]
        self.show()
        self.raise_()

    def paintEvent(self, event):
        p = QPainter(self)
        if not (WIN or MAC):
            p.fillRect(self.rect(), QColor("#fff9f4"))
        p.setRenderHint(QPainter.Antialiasing)
        now = time.monotonic()
        self.bits = [b for b in self.bits if now - b[0] < 0.92]
        area = QRegion()
        for start, x, y, drift, g, col in self.bits:
            t = (now - start) / 0.92
            k = 1 - (1 - t) ** 2
            p.save()
            p.setOpacity(min(1, t * 9, (1 - t) * 1.6))
            p.translate(x + drift * k, y - 59 * k)
            p.rotate(drift * t * 0.5)
            size = (0.6 + min(t * 2.6, 0.52) - max(0, t - 0.2) * 0.3) * 19
            f = QFont("Segoe UI Symbol" if WIN else "DejaVu Sans")
            f.setPixelSize(round(size))
            path = QPainterPath()
            path.addText(0, 0, f, g)
            path.translate(-path.boundingRect().center())
            p.setPen(QPen(QColor("#fff5db"), 2))
            p.drawPath(path)
            p.fillPath(path, QColor(col))
            if not (WIN or MAC):
                area |= QRegion(p.transform().map(path).toFillPolygon().toPolygon())
            p.restore()
        p.end()
        if not self.bits:
            self.hide()
        elif not (WIN or MAC):
            self.setMask(area)


class Pop(QWidget):
    def __init__(self, action):
        super().__init__(
            None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        )
        if not (WIN or MAC):
            self.setWindowFlag(Qt.BypassWindowManagerHint, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.action = action
        self.setStyleSheet(STYLE + "Pop{border:1px solid #dfbbab;}")
        self.box = QVBoxLayout(self)
        self.box.setContentsMargins(12, 9, 12, 9)
        self.setCursor(Qt.PointingHandCursor)

    def mouseReleaseEvent(self, e):
        self.action()


def supports_shadow():
    if WIN or MAC:
        return True
    # An uncomposited X11 session paints translucent Qt windows black.
    if not os.environ.get("DISPLAY"):
        return False
    try:
        import ctypes as ct
        x = ct.CDLL("libX11.so.6")
        x.XOpenDisplay.restype = ct.c_void_p
        d = ct.c_void_p(x.XOpenDisplay(None))
        if not d:
            return False
        try:
            atom = x.XInternAtom(d, ("_NET_WM_CM_S%d" % x.XDefaultScreen(d)).encode(), 1)
            return bool(atom and x.XGetSelectionOwner(d, atom))
        finally:
            x.XCloseDisplay(d)
    except (OSError, AttributeError):
        return False


HALO = 16 if supports_shadow() else 0


def soft_shadow(source):
    """Cache a blurred alpha silhouette, independent of animation timing."""
    shade = QPixmap(source.size())
    shade.fill(Qt.transparent)
    q = QPainter(shade)
    q.drawPixmap(0, 0, source)
    q.setCompositionMode(QPainter.CompositionMode_SourceIn)
    q.fillRect(shade.rect(), QColor(69, 38, 26, 45))
    q.end()
    scene = QGraphicsScene()
    item = scene.addPixmap(shade)
    blur = QGraphicsBlurEffect()
    blur.setBlurRadius(10)
    item.setGraphicsEffect(blur)
    out = QPixmap(shade.width()+2*HALO, shade.height()+2*HALO)
    out.fill(Qt.transparent)
    q = QPainter(out)
    scene.render(q, QRectF(out.rect()), QRectF(-HALO, -HALO-3, out.width(), out.height()))
    q.end()
    return out


class Thought(Pop):
    def __init__(self, action):
        super().__init__(action)
        self.setAttribute(Qt.WA_TranslucentBackground, bool(HALO))

    def paintEvent(self, e):
        p = QPainter(self)
        if not HALO:
            p.fillRect(self.rect(), QColor("#fff9f4"))
        p.setRenderHint(QPainter.Antialiasing)
        p.translate(HALO, HALO)
        w, h = self.width()-2*HALO, self.height()-2*HALO
        p.setBrush(QColor("#fffdf9"))
        p.setPen(QPen(QColor("#d97757"), 3))
        region = QRegion()
        ovals = [
            QRect(2, 2, w - 4, int(h * 0.79)),
            QRect(int(w * 0.66), int(h * 0.81), 21, 13),
            QRect(int(w * 0.75), int(h * 0.91), 11, 9),
        ]
        if HALO:
            if getattr(self, "shadowSize", None) != (w,h):
                mask = QPixmap(w,h)
                mask.fill(Qt.transparent)
                q = QPainter(mask)
                q.setBrush(Qt.black)
                for oval in ovals:
                    q.drawEllipse(oval)
                q.end()
                self.shadow = soft_shadow(mask)
                self.shadowSize = (w,h)
            p.drawPixmap(-HALO,-HALO,self.shadow)
        for rect in ovals:
            p.drawEllipse(rect)
            region |= QRegion(rect.adjusted(-2, -2, 2, 2), QRegion.Ellipse)
        p.end()
        if not HALO:
            self.setMask(region)


class Pet(QWidget):
    located = Signal(object)
    scanned = Signal(object)
    fetched = Signal(object)

    def __init__(self):
        super().__init__(
            None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        )
        if not (WIN or MAC):
            self.setWindowFlag(Qt.BypassWindowManagerHint, True)
        self.setWindowTitle("Claude 娘")
        self.setAttribute(Qt.WA_TranslucentBackground, bool(HALO))
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.cfg = DEFAULT | read(STATE / "prefs.json")
        if MAC:
            self.cfg["source"] = 0
        if self.cfg.get("dialogueVersion", 0) < 1:
            self.cfg["lines"] = list(
                dict.fromkeys((self.cfg.get("lines") or LINES) + DIALOGUE["regular"])
            )
            self.cfg["dialogueVersion"] = 1
        self.normalDeck = DialogueDeck()
        self.comboDeck = DialogueDeck()
        self.loadFrames()
        self.rows = []
        self.days = {}
        self.cache = {}
        self.q = ("Claude", 0, [], "读取中…")
        self.mode = 0
        self.press = None
        self.drag = False
        self.frame = 0
        self.until = 0
        self.flashID = 0
        self.hovered = 0
        self.expires = 0
        self.clicks = []
        self.fetching = False
        self.scanning = False
        self.area = QApplication.primaryScreen().availableGeometry()
        self.setCursor(Qt.OpenHandCursor)
        self.setToolTip("左键查看额度 · 右键观察窗 · 拖动贴边")
        self.previewTimer = QTimer(self)
        self.previewTimer.setSingleShot(True)
        self.previewTimer.timeout.connect(lambda: self.play(1))

        self.sounds = []
        for name in ["press", "release"]:
            s = Sample(name)
            self.sounds.append(s)
        self.pop = Thought(self.cycle)
        self.strip = Pop(
            lambda: self.panel.hide() if self.panel.isVisible() else self.open(1)
        )
        self.text = label("Claude · 整理中", "sub")
        self.text.setWordWrap(False)
        self.strip.box.setContentsMargins(9, 0, 9, 0)
        self.strip.setFixedHeight(18)
        self.strip.setToolTip("Claude Code 最近会话 · 点击展开上下文观察窗")
        self.composer = None
        self.anchorWorker = QProcess(self)
        self.anchorWorker.readyReadStandardOutput.connect(self.readAnchor)
        self.anchorBusy = False
        self.anchorPoll = QTimer(self)
        self.anchorPoll.timeout.connect(self.queryAnchor)
        self.anchorPoll.start(750)
        self.workerStarted = False
        QApplication.instance().aboutToQuit.connect(self.endAnchor)
        self.strip.box.addWidget(self.text)
        self.panel = Panel(self)
        self.quick = Quick(self)
        self.sparks = Sparks()
        if MAC:
            for tool in (self, self.pop, self.strip, self.sparks, self.panel, self.quick):
                tool.setAttribute(Qt.WA_MacAlwaysShowToolWindow, True)
        self.audio = VoiceWorker(self.sounds)
        self.fetched.connect(self.newQuota)
        self.scanned.connect(self.newScan)
        self.embedded = None
        self.pages = []
        self.pageNo = 0
        self.messageText = ""
        self.pop.action = self.nextBubble
        self.apply()
        self.lastMove = time.time()
        self.lastQ = 0
        self.began = None
        self.anim = QTimer(self)
        self.anim.timeout.connect(self.tick)
        self.lastTick = time.monotonic()
        self.squeeze = 0.0
        self.hostRect = None
        self.locator = ThreadPoolExecutor(max_workers=1)
        self.hostPending = False
        self.located.connect(self.relocate)
        self.snap = QPropertyAnimation(self, b"pos", self)
        self.snap.setEasingCurve(QEasingCurve.OutCubic)
        self.snap.valueChanged.connect(lambda _: self.place())
        self.snap.finished.connect(self.place)
        self.anim.setTimerType(Qt.PreciseTimer)
        self.anim.start(16)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.probe)
        self.timer.start(100 if WIN else 180)
        self.scanTimer = QTimer(self)
        self.scanTimer.timeout.connect(self.poll)
        self.scanTimer.start(2500)
        self.brokerBusy = False
        self.eventStamp = 0
        self.activity = {}
        self.scanKey = None
        self.follow()
        self.poll()

    def loadFrames(self):
        a = QPixmap(str(ROOT / "assets/claude.png"))
        assert not a.isNull()
        self.frames = []
        self.shadows = {}
        for i in range(6):
            b = (
                QPixmap(self.cfg["images"].get(str(i), ""))
                if str(i) in self.cfg["images"]
                else QPixmap()
            )
            self.frames.append(
                a.copy(i % 3 * 512, i // 3 * 512, 512, 512) if b.isNull() else b
            )

    def apply(self):
        side = self.cfg["size"] + 2*HALO
        self.setFixedSize(side, side)
        self.setWindowOpacity(self.cfg["opacity"] / 100)
        for s in self.sounds:
            s.setVolume(self.cfg["volume"] / 100)

    def setting(self, k, v):
        self.cfg[k] = v
        save(STATE / "prefs.json", self.cfg)
        self.apply()
        self.follow()
        self.panel.context()
        if k in ("fontPx", "bubble"):
            self.panel.previewText()
            if self.mode == 2:
                self.message(self.messageText, self.cfg["delay"])
        if self.mode == 1:
            self.quotaPop()

    def previewSound(self):
        self.play(0)
        self.previewTimer.start(230)

    def play(self, i):
        self.previewTimer.stop()
        if self.cfg["volume"] and not TEST:
            self.audio.submit(i)

    def contextBar(self, l, r):
        report = read(STATE / "status.json")
        cap = (
            self.cfg["limit"]
            or (report.get("limit") if report.get("sid") == r["id"] else 0)
            or 0
        )
        if cap >= r["context"] and cap:
            bar(
                l,
                "上下文估算",
                round(100 * r["context"] / cap, 1),
                f"{r['context']:,} / {cap:,}",
            )
        else:
            l.addWidget(
                label(
                    f"最近上下文  {r['context']:,} Token   ·   "
                    + ("未报告上限" if not cap else "上限小于记录值"),
                    "sub",
                )
            )

    def today(self):
        return num(sum(self.days.get(str(dt.date.today()), [])))

    def brokerPoll(self):
        try:
            broker()
        except Exception:
            pass
        finally:
            self.brokerBusy = False

    def poll(self):
        if (
            WIN
            and not TEST
            and not self.brokerBusy
            and (HOME / ".claude-cage-downloads/ClaudeDesk/refresh").exists()
        ):
            self.brokerBusy = True
            threading.Thread(target=self.brokerPoll, daemon=True).start()
        if time.time() - self.lastQ > 35:
            self.refresh(False)
        if self.scanning:
            return
        self.scanning = True

        def worker():
            try:
                self.scanned.emit(scan(self.cache))
            except Exception:
                self.scanned.emit(None)

        threading.Thread(target=worker, daemon=True).start()

    def refresh(self, manual=True):
        if self.fetching:
            return
        src = self.cfg["source"]
        self.fetching = True
        self.lastQ = time.time()
        self.panel.updateQuota()

        def worker():
            try:
                result = quota(src, manual)
            except Exception:
                result = ("Claude", 0, [], "读取失败，请检查额度组件和登录状态")
            self.fetched.emit((src, result))

        threading.Thread(target=worker, daemon=True).start()

    def newQuota(self, pair):
        self.fetching = False
        if self.cfg["source"] != pair[0]:
            self.refresh(False)
            return
        self.q = pair[1]
        self.panel.updateQuota()
        if self.q[1] and self.q[2]:
            history = read(STATE / "quota-trend.json")
            key = self.q[0]
            lst = history.get(key, [])
            if not lst or self.q[1] != lst[-1][0]:
                history[key] = (lst + [[self.q[1], self.q[2]]])[-200:]
                save(STATE / "quota-trend.json", history)
        if self.mode == 1 and self.pop.isVisible():
            self.quotaPop()

    def newScan(self, data):
        self.scanning = False
        if data is None:
            return
        rows, days = data
        key = (
            len(rows),
            rows[0]["time"] if rows else 0,
            sum(sum(v) for v in days.values()),
        )
        if key == self.scanKey:
            return
        prev = self.rows[0] if self.rows else None
        self.scanKey = key
        self.rows = rows
        self.days = days
        self.panel.updateData()
        if not rows:
            return
        r = rows[0]
        a, b, c, d = r["total"]
        self.text.setText(
            ("最近  ·  " if time.time() - r["time"] > 900 else "")
            + f"{r['turns']} 轮  ·  {num(a+b+c+d)}  ·  缓存 {c/max(1,a+b+c):.0%}  ·  上下文 {num(r['context'])}"
            + (f"  ·  {r['speed']} tok/s" if r.get("speed") else "")
        )
        self.strip.adjustSize()
        if time.time() - r["time"] > 120 or not self.cfg["notify"]:
            return
        if r["state"] == "wait":
            self.play(1)
            self.message(
                "有一步需要你确认："
                + ("回答问题" if r["detail"] == "AskUserQuestion" else "审阅计划"),
                10,
            )
        elif r["state"] == "busy" and not self.began:
            self.began = self.q
        elif (
            r["state"] == "idle"
            and prev
            and (prev["state"] != "idle" or r["count"] != prev["count"])
        ):
            self.flash(4, 3)
            line = f"这一轮记录了 {num(r['current'])} Token。"
            if (
                self.began
                and self.began[0] == self.q[0]
                and self.began[2]
                and self.q[2]
                and self.q[1] > self.began[1]
            ):
                n, left, resetAt = self.q[2][0]
                old = self.began[2][0]
                if n == old[0] and resetAt == old[2] and old[1] >= left:
                    line += f"  {n} −{old[1]-left:g}%"
            self.message(line, 10)
            self.began = None

    def activityCheck(self):
        ev = read(STATE / "event.json")
        if not ev or ev.get("ts", 0) <= self.eventStamp:
            return
        self.eventStamp = ev["ts"]
        self.activity = ev
        if time.time() - self.eventStamp > 12 or not self.cfg["notify"]:
            return
        if ev["state"] == "wait":
            self.play(1)
            self.message("请看一下这一步，需要你确认。  " + ev["tool"], 12)
        elif ev["event"] == "UserPromptSubmit":
            self.began = self.q
        elif ev["event"] == "Stop":
            self.flash(4, 3)
            if not self.scanning:
                self.poll()
        elif ev["event"] == "StopFailure":
            self.message("这轮没能完成，回到 Claude 看一下提示吧。", 10)
        elif ev["event"] == "PostToolUse" and self.mode == 2:
            self.hideBubble()

    def probe(self):
        if self.hostPending or self.press is not None:
            return
        if self.cfg["desktop"]:
            self.follow()
            return
        self.hostPending = True

        def work():
            try:
                h = host()
            except Exception:
                h = None
            self.located.emit(h)

        self.locator.submit(work)

    def relocate(self, h):
        self.hostPending = False
        self.hostRect = h
        self.timer.setInterval((100 if WIN else 180) if h and h[1] else 650)
        self.follow()

    def follow(self, animate=False):
        if not TEST and (STATE / "open-embedded").exists():
            (STATE / "open-embedded").unlink(missing_ok=True)
            self.openEmbedded()
        request = STATE / "show-panel"
        if request.exists() and not TEST:
            request.unlink(missing_ok=True)
            self.open(0)
        self.activityCheck()
        if self.press is not None:
            return
        if self.snap.state() == QAbstractAnimation.Running:
            return
        h = self.hostRect if not self.cfg["desktop"] else None
        if (
            not self.cfg["desktop"]
            and (not h or not h[1])
            and not TEST
            and not self.panel.isVisible()
            and not self.pop.underMouse()
        ):
            self.composer = None
            self.hide()
            self.quick.hide()
            self.pop.hide()
            self.strip.hide()
            self.mode = 0
            return
        sc = QApplication.primaryScreen()
        self.area = sc.availableGeometry()
        if h:
            x, y, w, ht = h[0]
            ratio = 1 if MAC else sc.devicePixelRatio()
            for screen in QApplication.screens():
                g = screen.geometry()
                r = 1 if MAC else screen.devicePixelRatio()
                if (
                    g.x() <= x + w / 2 < g.x() + g.width() * r
                    and g.y() <= y + ht / 2 < g.y() + g.height() * r
                ):
                    sc = screen
                    ratio = r
                    break
            g = sc.geometry()
            self.area = QRect(
                g.x() + round((x - g.x()) / ratio),
                g.y() + round((y - g.y()) / ratio),
                round(w / ratio),
                round(ht / ratio),
            ).intersected(sc.availableGeometry())
        a = self.area
        e = self.cfg["edge"]
        f = self.cfg["fraction"]
        a = a.adjusted(-HALO,-HALO,HALO,HALO)
        w = max(0, a.width() - self.width())
        ht = max(0, a.height() - self.height())
        target = QPoint(
            a.x() + round(w * (0 if e == "left" else 1 if e == "right" else f)),
            a.y() + round(ht * (0 if e == "top" else 1 if e == "bottom" else f)),
        )
        if animate and target != self.pos():
            self.snap.setDuration(
                min(235, 110 + (target - self.pos()).manhattanLength() // 3)
            )
            self.snap.setStartValue(self.pos())
            self.snap.setEndValue(target)
            self.snap.start()
        elif target != self.pos():
            self.move(target)
        if not self.isVisible():
            self.anim.setInterval(16)
            self.show()
        if not (WIN or MAC) and not self.panel.isVisible():
            self.raise_()
        self.strip.setVisible(bool(self.rows and self.cfg["strip"]))
        self.place()

    def endAnchor(self):
        if self.anchorWorker.state() != QProcess.NotRunning:
            self.anchorWorker.closeWriteChannel()
            if not self.anchorWorker.waitForFinished(300):
                self.anchorWorker.kill()

    def queryAnchor(self):
        if MAC:  # Use the independent bottom-center strip without Accessibility access.
            return
        if (
            not self.isVisible()
            or not self.cfg["strip"]
            or self.cfg["desktop"]
            or self.anchorBusy
        ):
            return
        worker = self.anchorWorker
        if not self.workerStarted:
            self.workerStarted = True
            if WIN:
                worker.start(
                    "powershell.exe",
                    [
                        "-NoLogo",
                        "-NoProfile",
                        "-NonInteractive",
                        "-WindowStyle",
                        "Hidden",
                        "-File",
                        str(ROOT / "composer.ps1"),
                    ],
                )
            else:
                worker.start(sys.executable, [str(ROOT / "composer.py")])
        if worker.state() != QProcess.Running:
            return
        from host import active_handle

        self.anchorBusy = True
        worker.write((str(active_handle) + "\n").encode())

    def readAnchor(self):
        while self.anchorWorker.canReadLine():
            parts = bytes(self.anchorWorker.readLine()).strip().split()
            self.anchorBusy = False
            self.composer = None
            if len(parts) == 2:
                try:
                    x, y = map(int, parts)
                    sc = (
                        QApplication.screenAt(self.area.center())
                        or QApplication.primaryScreen()
                    )
                    g = sc.geometry()
                    r = sc.devicePixelRatio()
                    pos = QPoint(
                        g.x() + round((x - g.x()) / r),
                        g.y() + round((y - g.y()) / r) + 3,
                    )
                    if self.area.contains(pos):
                        self.composer = pos
                except ValueError:
                    pass
            self.place()

    def place(self):
        a = self.area
        for b in [self.strip, self.pop]:
            if not b.isVisible():
                continue
            x = self.x() + (self.width() - b.width()) // 2
            y = self.y() - b.height() - 4 + 2*HALO
            if b is self.strip:
                center = (
                    self.composer
                    if self.composer and not self.cfg["desktop"]
                    else QPoint(a.center().x(), a.bottom() - b.height() - 3)
                )
                x = center.x() - b.width() // 2
                y = center.y()
            elif y < a.y():
                y = self.y() + self.height() + 4 - 2*HALO
            b.move(
                max(a.left(), min(a.right() - b.width() + 1, x)),
                max(a.top(), min(a.bottom() - b.height() + 1, y)),
            )

    def tick(self):
        now = time.time()
        clock = time.monotonic()
        delta = clock - self.lastTick
        self.lastTick = clock
        target = 0.095 if self.press is not None and not self.drag else 0
        self.squeeze += (target - self.squeeze) * (1 - math.exp(-delta * 31))
        if self.quick.isVisible() and self.quick.badge.text() != LABELS[self.frame]:
            self.quick.badge.setText(LABELS[self.frame])
        if self.sparks.isVisible():
            self.sparks.update()
        if self.mode:
            if self.pop.underMouse():
                self.expires += delta
            if now > self.expires:
                self.hideBubble()
        r = self.rows[0] if self.rows else {}
        state = r.get("state") if now - r.get("time", 0) < 300 else "idle"
        if now - self.eventStamp < 300 and self.eventStamp >= r.get("time", 0) - 2:
            state = self.activity.get("state", state)
        self.frame = (
            3
            if self.press is not None
            else (
                self.flashID
                if now < self.until
                else (
                    2
                    if state == "wait"
                    else 1 if state == "busy" else 5 if now - self.lastMove > 480 else 0
                )
            )
        )
        if self.isVisible():
            if self.anim.interval() != 16:
                self.anim.setInterval(16)
            self.update()
        elif self.anim.interval() != 180:
            self.anim.setInterval(180)

    def paintEvent(self, e):
        p = QPainter(self)
        if not HALO:
            p.fillRect(self.rect(), QColor("#fff9f4"))
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.translate(HALO, HALO)
        w = self.width() - 2*HALO
        t = time.time()
        phase = (1 + math.sin(t * (6 if self.frame in (1, 2) else 2.25))) * 0.012
        elapsed = t - getattr(self, "rebound", 0)
        dy = w * (phase + self.squeeze)
        img = self.frames[self.frame]
        sx = sy = 1.0
        angle = 0.0
        if 0 <= elapsed < 0.38:
            t0 = elapsed / 0.38
            f = t0 / 0.45 if t0 < 0.45 else (t0 - 0.45) / 0.55
            f = 1 - (1 - f) ** 2
            if t0 < 0.45:
                sx, sy, angle = 1.04 - 0.07 * f, 0.94 + 0.10 * f, -2 + 4 * f
            else:
                sx, sy, angle = 0.97 + 0.03 * f, 1.04 - 0.04 * f, 2 - 2 * f
        p.save()
        p.translate(w / 2, w)
        p.rotate(angle)
        p.scale(sx, sy)
        p.translate(-w / 2, -w)
        if HALO:
            key = (w, img.cacheKey())
            if key not in self.shadows:
                if len(self.shadows) >= 6:
                    self.shadows.clear()
                self.shadows[key] = soft_shadow(img.scaled(w,w,Qt.IgnoreAspectRatio,Qt.SmoothTransformation))
            shadow = self.shadows[key]
            p.drawPixmap(QRectF(-HALO,dy-HALO,w+2*HALO,w-dy+2*HALO),shadow,QRectF(shadow.rect()))
        p.drawPixmap(QRectF(0.0, dy, w, w - dy), img, QRectF(img.rect()))
        p.restore()
        if not HALO:
            offset = round(dy)
            key = (
                img.cacheKey(),
                w,
                offset,
                round(angle, 1),
                round(sx, 2),
                round(sy, 2),
            )
            if getattr(self, "lastMask", None) != key:
                if not hasattr(self, "masks") or len(self.masks) > 100:
                    self.masks = {}
                if key not in self.masks:
                    alpha = QImage(w, w, QImage.Format_ARGB32_Premultiplied)
                    alpha.fill(Qt.transparent)
                    q = QPainter(alpha)
                    q.setRenderHint(QPainter.SmoothPixmapTransform)
                    q.translate(w / 2, w)
                    q.rotate(angle)
                    q.scale(sx, sy)
                    q.translate(-w / 2, -w)
                    q.drawPixmap(QRectF(0.0, dy, w, w - dy), img, QRectF(img.rect()))
                    q.end()
                    self.masks[key] = QRegion(
                        QBitmap.fromImage(alpha.createAlphaMask(Qt.ThresholdDither))
                    )
                self.setMask(self.masks[key])
                self.lastMask = key
        if self.frame == 4 and t < self.until:
            p.setPen(QColor("#ffba44"))
            p.setFont(QFont("Sans Serif", 14, QFont.Bold))
            p.drawText(4, 22, "✦")
        p.end()

    def flash(self, i, seconds):
        self.flashID = i
        self.until = time.time() + seconds

    def openEmbedded(self):
        if self.embedded and self.embedded.poll() is None:
            return
        runtime = ROOT / "runtime/electron.exe"
        if not runtime.exists():
            runtime = ROOT / "electron/node_modules/electron/dist/electron.exe"
        if runtime.exists():
            self.panel.hide()
            self.embedded = subprocess.Popen(
                [str(runtime), str(ROOT / "electron")], cwd=ROOT
            )

    def open(self, i):
        self.hideBubble()
        self.quick.hide()
        self.panel.tabs.setCurrentIndex(i)
        a = self.area
        self.panel.setFixedSize(
            min(704, max(520, a.width() - 38)), min(584, max(390, a.height() - 78))
        )
        self.panel.move(
            a.center() - QPoint(self.panel.width() // 2, self.panel.height() // 2)
        )
        self.panel.contextScroll.verticalScrollBar().setValue(0)
        self.panel.showNormal()
        self.panel.raise_()
        self.panel.activateWindow()

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            self.hideBubble()
            if self.quick.isVisible():
                self.quick.hide()
            else:
                self.quick.refresh()
                self.quick.show()
                self.quick.place()
                self.quick.raise_()
            return
        if e.button() != Qt.LeftButton:
            return
        self.quick.hide()
        self.snap.stop()
        self.press = e.globalPosition().toPoint()
        self.origin = self.pos()
        self.drag = False
        self.play(0)
        self.lastMove = time.time()

    def mouseMoveEvent(self, e):
        if self.press is None:
            return
        d = e.globalPosition().toPoint() - self.press
        if d.manhattanLength() < 5 and not self.drag:
            return
        if not self.drag:
            self.drag = True
            self.hideBubble()
        p = self.origin + d
        a = self.area.adjusted(-HALO,-HALO,HALO,HALO)
        self.move(
            max(a.x(), min(p.x(), a.right() - self.width() + 1)),
            max(a.y(), min(p.y(), a.bottom() - self.height() + 1)),
        )
        self.place()

    def dock(self):
        a = self.area.adjusted(-HALO,-HALO,HALO,HALO)
        x = self.x() - a.x()
        y = self.y() - a.y()
        w = max(1, a.width() - self.width())
        h = max(1, a.height() - self.height())
        edge = min(
            [
                (x, "left", y / h),
                (w - x, "right", y / h),
                (y, "top", x / w),
                (h - y, "bottom", x / w),
            ]
        )
        self.cfg.update(edge=edge[1], fraction=max(0, min(1, edge[2])))
        save(STATE / "prefs.json", self.cfg)
        self.follow(True)

    def mouseReleaseEvent(self, e):
        if self.press is None:
            return
        self.press = None
        self.play(1)
        if not self.drag:
            self.rebound = time.time()
        if self.drag:
            self.dock()
            return
        now = time.time()
        self.clicks = (
            self.clicks if self.clicks and now - self.clicks[-1] <= 1.6 else []
        ) + [now]
        self.sparks.burst(e.globalPosition().toPoint(), len(self.clicks) >= 3)
        self.flash(3, 0.36)
        if len(self.clicks) >= 3:
            self.flash(4, 2)
            self.clicks = []
            self.message(self.comboDeck.draw(DIALOGUE["combo"], True), 4)
        else:
            self.cycle()

    def hideBubble(self):
        self.mode = 0
        self.pop.hide()

    def lineWidth(self):
        scale = self.cfg["bubble"] / 100
        return max(
            210,
            min(
                max(int(228 * scale),12*self.cfg["fontPx"]),
                int(16 * self.cfg["fontPx"]),
                int(self.area.width() * 0.58),
            ),
        )

    def nextBubble(self):
        if self.mode == 2 and self.pageNo + 1 < len(self.pages):
            self.pageNo += 1
            self.drawMessage(self.cfg["delay"])
        else:
            self.cycle()

    def drawMessage(self, secs):
        clear(self.pop.box)
        text = "\n".join(self.pages[self.pageNo])
        self.speech = label(text)
        self.speech.setWordWrap(False)
        self.pop.box.addWidget(self.speech)
        if len(self.pages) > 1:
            self.pop.box.addWidget(
                label(f"{self.pageNo+1} / {len(self.pages)}   ·   点击翻页", "sub")
            )
        self.display(secs)

    def display(self, secs):
        scale = self.cfg["bubble"] / 100
        if self.mode == 2:
            width = self.lineWidth()
            px = self.cfg["fontPx"]
            font = QFont(QApplication.font())
            font.setPixelSize(px)
            font.setBold(True)
            lh = QFontMetricsF(font).lineSpacing()
            content = math.ceil(lh * len(self.pages[self.pageNo])) + (
                28 if len(self.pages) > 1 else 0
            )
            oval = max(round(108 * scale), int(content * 1.52) + 18)
            height = math.ceil(oval / 0.79)
            inset = math.ceil(width * 0.205)
            pad = max(8, (oval - content) // 2 - 4)
            self.pop.setFixedSize(width + 2 * inset + 8, height)
            self.pop.box.setContentsMargins(inset, pad, inset, height - oval + pad)
        else:
            px = round(13 * scale)
            self.pop.setFixedSize(int(338 * scale), int(204 * scale))
            self.pop.box.setContentsMargins(
                int(54 * scale), int(22 * scale), int(54 * scale), int(73 * scale)
            )
        if HALO:
            self.pop.setFixedSize(self.pop.size() + QSize(2*HALO, 2*HALO))
            margins = self.pop.box.contentsMargins()
            self.pop.box.setContentsMargins(margins + QMargins(HALO,HALO,HALO,HALO))
        self.pop.box.setSpacing(1)
        for lab in self.pop.findChildren(QLabel):
            lab.setAlignment(Qt.AlignCenter)
        if not self.isVisible():
            self.mode = 0
            return
        self.pop.setStyleSheet(
            "QWidget{background:transparent;color:#bd5026;} QLabel{font-size:"
            + str(px)
            + "px;font-weight:bold;} QLabel#balance{font-size:"
            + str(round(24 * scale))
            + "px;color:#d65f2d;} QProgressBar{background:#ebdfd6;border:none;border-radius:3px;min-height:6px;max-height:6px} QProgressBar::chunk{background:#d46b3c;border-radius:3px} QProgressBar#left::chunk{background:#169b79} QLabel#sub{font-size:11px;font-weight:normal} QPushButton{border:0;font-weight:bold;color:#a33b13;}"
        )
        self.pop.show()
        self.pop.adjustSize()
        self.place()
        self.expires = time.time() + (secs or 1e9)
        QTimer.singleShot(25, self.fit)

    def fit(self):
        self.pop.adjustSize()
        self.place()

    def quotaPop(self):
        self.mode = 1
        b = self.pop.box
        clear(b)
        if not self.q[2]:
            b.addWidget(button("查看额度来源", lambda: self.open(0)))
        gauges(b, self, self.rows[0] if self.rows else None, True)
        self.display(self.cfg["delay"])

    def message(self, line, secs):
        self.mode = 2
        self.messageText = line
        font = QFont(QApplication.font())
        font.setPixelSize(self.cfg["fontPx"])
        font.setBold(True)
        fm = QFontMetricsF(font)
        rows = balanced(line, fm.horizontalAdvance, self.lineWidth())
        count = max(2, min(5, int((self.area.height() - 120) / (fm.lineSpacing() * 2))))
        self.pages = [rows[i : i + count] for i in range(0, len(rows), count)]
        self.pageNo = 0
        self.drawMessage(secs)

    def cycle(self):
        if self.mode == 0:
            self.quotaPop()
            self.refresh(WIN and self.cfg["source"] == 0)
        elif self.mode == 1:
            line = self.normalDeck.draw(self.cfg["lines"])
            items = {
                k: str(round(v, 1)) + "%"
                for k, v, t in self.q[2]
                if not t or t > time.time()
            }
            for k, v in [
                ("today", self.today()),
                ("week", items.get("每周", "待刷新")),
                ("5h", items.get("5 小时", "待刷新")),
                ("model", self.rows[0]["model"] if self.rows else "Claude"),
            ]:
                line = line.replace("{" + k + "}", v)
            self.message(line, self.cfg["delay"])
        else:
            self.hideBubble()


if __name__ == "__main__":
    if sys.platform == "darwin" and "--mac-check" in sys.argv:
        from macos import smoke_test
        sys.exit(smoke_test(Pet))
    app = QApplication(sys.argv)
    if WIN and ("--enable-follow" in sys.argv or "--disable-follow" in sys.argv):
        from follow_windows import setup
        remove = "--disable-follow" in sys.argv
        try:
            setup(ROOT, remove)
        except Exception as exc:
            if "--quiet" not in sys.argv:
                from PySide6.QtWidgets import QMessageBox
                QMessageBox.warning(None, "ClaudeDesk", "请先退出旧版挂件，检查安装目录后重试。\n" + str(exc))
            sys.exit(1)
        if "--quiet" not in sys.argv:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(None, "ClaudeDesk", "已关闭自动跟随。" if remove else "已启用自动跟随。以后直接打开官方 Claude 即可。")
        sys.exit(0)
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(False)
    app.setFont(QFont("Microsoft YaHei UI" if WIN else "PingFang SC" if MAC else "Noto Sans CJK SC", 13 if MAC else 10))
    if (
        WIN
        and not TEST
        and getattr(sys, "frozen", False)
        and not any(x in sys.argv for x in ("--background", "--panel", "--embedded","--check-embedded"))
    ):
        try:
            os.startfile(r"shell:AppsFolder\Claude_pzs8sxrjxfjjc!Claude")
        except OSError:
            sys.argv.append("--embedded")
    if "--check-embedded" in sys.argv:
        result=subprocess.run([str(ROOT/"runtime/electron.exe"),str(ROOT/"electron"),"--desk-test"],cwd=ROOT)
        sys.exit(result.returncode)
    lock = QLockFile(str(STATE / "instance.lock"))
    if not TEST and not lock.tryLock(0):
        if "--embedded" in sys.argv:
            (STATE / "open-embedded").touch()
        if "--panel" in sys.argv:
            (STATE / "show-panel").touch()
        sys.exit(0)
    pet = Pet()
    if MAC and not TEST:
        from macos import install_menu
        install_menu(app, pet)
    if WIN and "--follow" in sys.argv:
        from follow_windows import event

        def check_desktop():
            if not event("Visible") and not (pet.embedded and pet.embedded.poll() is None):
                app.quit()

        lifecycle = QTimer(app)
        lifecycle.timeout.connect(check_desktop)
        lifecycle.start(500)
    if "--embedded" in sys.argv:
        pet.openEmbedded()
    if "--panel" in sys.argv:
        pet.open(0)
    if TEST:
        if getattr(sys,"frozen",False):
            sys.stdout=sys.stderr=open(STATE/"bundle.log","w",encoding="utf-8")
        from verify import check

        QTimer.singleShot(800, lambda: check(pet, HALO))
    sys.exit(app.exec())
