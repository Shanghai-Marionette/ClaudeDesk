import math, random, threading, traceback
from data import *
from lettering import SAMPLE, balanced
from host import host
from PySide6.QtCore import *
from PySide6.QtGui import *
from PySide6.QtWidgets import *

TEST = "--test" in sys.argv
LABELS = ["待机", "思考", "待确认", "摸头", "完成", "小憩"]
LINES = [
    "让我先把问题理清楚，再陪你拆成小步骤。",
    "这次先从最小的改动开始，好吗？",
    "今天已经读写了 {today} Token。喝口水，再翻下一页。",
    "我把上下文收好了。你想从哪儿接着写？",
    "先别急着点确认，看看我要改的是哪个文件。",
    "每周额度还剩 {week}。给明天的灵感也留一点吧。",
]
DIALOGUE = read(ROOT / "assets/dialogue.json")
LINES.extend(DIALOGUE["regular"])


class DialogueDeck:
    def __init__(self):
        self.keys = ()
        self.remaining = []
        self.last = None

    def draw(self, lines, classic=False):
        keys = tuple(dict.fromkeys(lines))
        if self.keys != keys:
            self.keys = keys
            self.remaining = []
        if not self.remaining:
            self.remaining = list(keys)
            random.shuffle(self.remaining)
            if classic and self.last is None:
                self.remaining.remove(keys[0])
                self.remaining.append(keys[0])
            elif len(keys) > 1 and self.remaining[-1] == self.last:
                self.remaining[0], self.remaining[-1] = (
                    self.remaining[-1],
                    self.remaining[0],
                )
        self.last = self.remaining.pop()
        return self.last


DEFAULT = dict(
    size=144,
    opacity=100,
    volume=40,
    delay=8,
    bubble=100,
    fontPx=16,
    notify=True,
    strip=True,
    edge="right",
    fraction=0.72 if WIN else 1.0,
    source=0,
    limit=0,
    lines=LINES,
    images={},
    desktop=not (WIN or MAC) and not os.getenv("DESK_PROFILE"),
)
STYLE = """
QWidget{color:#382c28;background:#fcf9f5;font-size:14px}
QLabel{background:transparent}
QLabel#heading{font-size:23px;font-weight:bold;color:#512e23}
QLabel#sub{font-size:12px;color:#826b61}
QFrame#card,QScrollArea,QTableWidget,QTextEdit{border:1px solid #ebdfd5;border-radius:12px;background:white}
QPushButton,QComboBox,QSpinBox{padding:7px 10px;border-radius:8px;border:1px solid #e6d8cd;background:white}
QPushButton:hover,QTabBar::tab:selected{background:#f9e2d4;color:#993f1c}
QPushButton#primary{background:#b84e29;color:white;border:0;font-weight:bold}
QPushButton#day{padding:0;border:0;border-radius:3px}
QTabBar::tab{padding:9px 13px;margin:0 3px 5px 0;border-radius:8px}
QTabWidget::pane{border:0}
QProgressBar{background:#ede6de;border:none;border-radius:4px;max-height:8px;min-height:8px}
QProgressBar::chunk{background:#ce613a;border-radius:4px}
QTableWidget::item:selected{background:#f6d9c6;color:#562918}
QHeaderView::section{background:#f7eee7;color:#83503d;padding:5px;border:0}
QToolTip{background:#fff7ee;color:#492a1c}
"""


STYLE += """
QWidget{background:#faf8f5;color:#382f2b;font-size:13px}
QLabel,QCheckBox{background:transparent}
QLabel#heading{font-size:21px;font-weight:700;color:#382620}
QLabel#sub{font-size:12px;color:#806f67}
QLabel#num{font-size:22px;font-weight:700;color:#382620}
QLabel#caption{font-size:14px;font-weight:bold}
QTabBar::tab{color:#857570;padding:10px 23px;border-radius:0;margin:0;border-bottom:2px solid #e9e3dc}
QTabBar::tab:selected{background:transparent;color:#b84925;font-weight:bold;border-bottom:2px solid #c95530}
QTabBar::tab:hover{background:#f7ede6}
QPushButton,QSpinBox,QComboBox{background:white;border:1px solid #e6ddd5;border-radius:9px;padding:7px 12px}
QPushButton#primary{background:#b94926;color:white;padding:10px 19px;border-radius:10px}
QPushButton#primary:hover{background:#943414}
QPushButton#face{background:transparent;border:none;padding:4px}
QPushButton#face:hover{background:#fae1ce}
QPushButton:hover{border-color:#d98966;background:#fff4ec}
QPushButton:pressed{background:#f6d6c3}
QFrame#card{background:white;border:1px solid #ebe3db;border-radius:16px}
QTableWidget{alternate-background-color:#fcf9f6;outline:0}
QHeaderView::section{background:#f4ede7;color:#724a38;padding:8px;border:none}
QSlider::groove:horizontal{height:5px;background:#eae2db;border-radius:2px}
QSlider::sub-page:horizontal{background:#c85832;border-radius:2px}
QSlider::handle:horizontal{width:13px;background:white;border:2px solid #c85832;border-radius:8px;margin:-6px 0}
QScrollBar:vertical{width:8px;background:transparent}
QScrollBar::handle:vertical{background:#d8c7b9;min-height:28px;border-radius:4px}
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height:0}
QProgressBar::chunk{background:#d5663b;border-radius:4px}
"""


STYLE += """
QWidget{color:#86402a;background:#fffaf6}
QLabel{background:transparent;color:#a54a28}
QLabel#heading,QLabel#caption,QLabel#num{color:#c55228}
QLabel#sub{color:#92543c}
QLabel#badge{color:#ab461f;background:#ffe1ce;border-radius:10px;padding:3px 9px;font-weight:bold}
QLabel#smallNum{color:#bb4922;font-size:17px;font-weight:bold}
QFrame#tile{background:#f9eee6;border-radius:10px;border:none}
QPushButton#primary{background:#d05c32;color:white}
QProgressBar::chunk{background:#d96c43}
QProgressBar{background:#eadcd2}
QTextBrowser{background:#fffaf6;color:#87472f;border:0}
"""


STYLE += """
QWidget {background:#f9f8f6;color:#353337}
QLabel {background:transparent;color:#474248}
QLabel#heading{color:#b94e26;font-size:17px}
QLabel#caption{color:#47352e;font-size:13px}
QLabel#sub{color:#756962;font-size:11px}
QLabel#smallNum{font-size:16px;color:#383033}
QLabel#num{font-size:18px;color:#c5572c}
QFrame#tile{background:#f0ede9;border:1px solid #e9e3dc;border-radius:10px}
QFrame#section{background:#fffefd;border:1px solid #e7e0d9;border-radius:11px}
QPushButton#close{background:#ffede3;color:#ab441e;border:1px solid #edc3ae;font-weight:600;padding:6px 12px}
QPushButton#close:hover{background:#fed5c2}
QTabBar::tab{padding:7px 16px}
QPushButton,QComboBox,QSpinBox{padding:5px 8px}
QProgressBar{background:#e6e5e1;min-height:7px;max-height:7px;border-radius:3px}
QProgressBar::chunk{background:#d76b3e;border-radius:3px}
QProgressBar#left::chunk{background:#179d7e}
QProgressBar#low::chunk{background:#d45a37}
QLabel#left{color:#117f69;font-weight:600}
"""


def section(parent):
    w = QFrame()
    w.setObjectName("section")
    l = QVBoxLayout(w)
    l.setContentsMargins(13, 10, 13, 10)
    l.setSpacing(5)
    parent.addWidget(w)
    return l


def capacity(p, r):
    d = read(STATE / "status.json")
    cap = p.cfg.get("limit") or (d.get("limit") if d.get("sid") == r["id"] else None)
    if cap and cap >= r["context"]:
        return cap, False
    return 1000000, True


def context_meter(l, p, r):
    cap, ref = capacity(p, r)
    bar(
        l,
        "上下文已用",
        100 * r["context"] / cap,
        f"{num(r['context'])} / {num(cap)}" + (" 参考" if ref else ""),
    )


def gauges(l, p, r, mini=False):
    for key, title in [(300, "5 小时剩余"), (10080, "每周剩余")]:
        match = next(
            (
                w
                for w in p.q[2]
                if (
                    ("5" in w[0] and "小时" in w[0])
                    if key == 300
                    else w[0] in ("每周", "周额度", "周", "7 天")
                )
            ),
            None,
        )
        if match and (not match[2] or match[2] > time.time()):
            bar(l, title, match[1], "" if mini else reset(match[2]), True)
        else:
            l.addLayout(
                row(label(title), None, label("待刷新" if match else "暂无数据", "sub"))
            )
    if r:
        context_meter(l, p, r)


def tile(title, value):
    w = QFrame()
    w.setObjectName("tile")
    v = QVBoxLayout(w)
    v.setContentsMargins(13, 9, 13, 10)
    v.setSpacing(3)
    v.addWidget(label(title, "sub"))
    v.addWidget(label(value, "smallNum"))
    return w


class Quick(QWidget):
    def __init__(self, p):
        super().__init__(
            None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        )
        self.p = p
        self.setStyleSheet(STYLE)
        self.setWindowTitle("Claude 娘 · 快览")
        if not (WIN or MAC):
            self.setWindowFlag(Qt.BypassWindowManagerHint, True)
        self.setFixedWidth(402)
        box = QVBoxLayout(self)
        box.setContentsMargins(1, 1, 1, 1)
        frame = QFrame()
        frame.setObjectName("card")
        box.addWidget(frame)
        l = QVBoxLayout(frame)
        l.setContentsMargins(17, 14, 17, 14)
        l.setSpacing(10)
        self.badge = label("待机", "badge")
        self.model = label("", "sub")
        l.addLayout(
            row(
                label("✦  Claude 娘", "caption"),
                self.badge,
                None,
                self.model,
                button("×", self.hide),
            )
        )
        self.body = QVBoxLayout()
        self.body.setSpacing(8)
        l.addLayout(self.body)
        self.source = QComboBox()
        self.source.addItems(
            [p.panel.source.itemText(i) for i in range(p.panel.source.count())]
        )
        self.source.setCurrentIndex(p.panel.source.currentIndex())
        self.source.currentIndexChanged.connect(p.panel.source.setCurrentIndex)
        p.panel.source.currentIndexChanged.connect(self.source.setCurrentIndex)
        l.addLayout(row(label("额度来源", "sub"), None, self.source))
        self.login = button("登录 Windows 额度组件", p.panel.login.click)
        l.addWidget(self.login)
        self.reload = button("刷新", lambda: p.refresh(True))
        l.addLayout(
            row(
                button("上下文观察窗", lambda: p.open(1), "primary"),
                button("每日统计", lambda: p.open(2)),
                self.reload,
                button("设置", lambda: p.open(3)),
            )
        )

    def refresh(self):
        l = self.body
        clear(l)
        p = self.p
        self.badge.setText(LABELS[p.frame])
        self.reload.setEnabled(not p.fetching)
        self.login.setVisible(WIN and not p.cfg["source"] and not p.q[2])
        if p.rows:
            r = p.rows[0]
            a, b, c, d = r["total"]
            self.model.setText(r["model"][:24])
            l.addLayout(
                row(
                    label("上下文长度", "caption"),
                    None,
                    label(f"{r['context']:,} Token"),
                )
            )
            context_meter(l, p, r)
            l.addSpacing(5)
            l.addLayout(
                row(
                    label("本对话已使用 Token", "caption"),
                    None,
                    label(f"{r['turns']} 轮   {r['count']} 次请求", "sub"),
                )
            )
            l.addLayout(
                row(
                    tile("累计 Token", num(a + b + c + d)),
                    tile("缓存命中率", f"{100*c/max(1,a+b+c):.1f}%"),
                )
            )
            l.addWidget(
                label(
                    f"新输入 {num(a)}    写缓存 {num(b)}    读缓存 {num(c)}    输出 {num(d)}",
                    "sub",
                )
            )
        l.addSpacing(5)
        l.addLayout(
            row(label("模型剩余额度", "caption"), None, label(stamp(p.q[1]), "sub"))
        )
        if p.q[3]:
            l.addWidget(label(p.q[3], "sub"))
        for name, v, t in p.q[2][:4]:
            if t and t <= time.time():
                l.addWidget(label(name + "   重置后待更新"))
            else:
                bar(l, name + "剩余", v, reset(t), True)
        if p.q[2] and time.time() - p.q[1] > 900:
            l.addWidget(label("历史采样 · 请刷新核对", "sub"))
        QTimer.singleShot(0, self.place)

    def place(self):
        if not self.isVisible():
            return
        self.adjustSize()
        a = self.p.area
        x = (
            self.p.x() - self.width() - 12
            if self.p.x() > a.center().x()
            else self.p.x() + self.p.width() + 12
        )
        self.move(
            max(a.x(), min(x, a.right() - self.width() + 1)),
            max(
                a.y(),
                min(
                    self.p.y() + self.p.height() - self.height(),
                    a.bottom() - self.height() + 1,
                ),
            ),
        )

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.hide()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.windowHandle().startSystemMove()


def label(s="", name=""):
    l = QLabel(s)
    l.setObjectName(name)
    l.setTextFormat(Qt.PlainText)
    l.setWordWrap(True)
    return l


def button(s, fn, name=""):
    b = QPushButton(s)
    b.setObjectName(name)
    b.clicked.connect(lambda checked=False: fn())
    b.setCursor(Qt.PointingHandCursor)
    return b


def row(*args):
    r = QHBoxLayout()
    for a in args:
        if isinstance(a, QLabel):
            a.setWordWrap(False)
        if a is None:
            r.addStretch()
        else:
            r.addWidget(a)
    return r


def clear(l):
    while l.count():
        a = l.takeAt(0)
        if a.widget():
            a.widget().hide()
            a.widget().deleteLater()
        if a.layout():
            clear(a.layout())


def bar(l, name, v, detail="", remaining=False):
    v = max(0, min(100, v))
    color = "low" if remaining and v <= 15 else "left" if remaining else "caption"
    text = label(f"{round(v,1):g}% ", color)
    text.setWordWrap(False)
    l.addLayout(row(label(name), None, label(detail, "sub"), text))
    b = QProgressBar()
    b.setObjectName(color)
    b.setTextVisible(False)
    b.setRange(0, 1000)
    b.setValue(round(10 * v))
    l.addWidget(b)


def table(head):
    t = QTableWidget(0, len(head))
    t.setHorizontalHeaderLabels(head)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    t.verticalHeader().hide()
    t.setEditTriggers(QAbstractItemView.NoEditTriggers)
    t.setShowGrid(False)
    t.setAlternatingRowColors(True)
    return t


def fill(t, rows):
    t.setRowCount(len(rows))
    for i, r in enumerate(rows):
        for j, x in enumerate(r):
            it = QTableWidgetItem(str(x))
            it.setTextAlignment(Qt.AlignCenter)
            t.setItem(i, j, it)


def metrics(r):
    a, b, c, d = r["total"]
    return (
        f"{num(a+b+c+d)} Token   ·   {r['turns']} 轮   ·   {r['count']} 次请求   ·   缓存命中 {100*c/max(1,a+b+c):.1f}%"
        + (f"  ·  {r['speed']} tok/s" if r.get("speed") else "")
    )


def qview(l, q, short=False):
    clear(l)
    title, ts, items, note = q
    if not short:
        l.addLayout(
            row(label("模型额度与重置时间", "caption"), None, label(stamp(ts), "sub"))
        )
        if note:
            l.addWidget(label(note, "sub"))
        for name, left, t in items:
            if t and t < time.time():
                l.addWidget(label(name + " · 等待重置后更新"))
            else:
                bar(l, name + "剩余", left, reset(t), True)
        if items and time.time() - ts > 900:
            l.addWidget(label("历史采样 · 请刷新核对", "sub"))
        return
    l.addLayout(row(label(title), None, label(stamp(ts), "sub")))
    if note:
        l.addWidget(label(note, "sub"))
    for name, left, t in (items[:2] if short else items):
        if t and t < time.time():
            l.addWidget(label(name + "   已到重置时间，等待更新"))
        else:
            bar(l, name + "剩余", left, reset(t), True)
    if ts and time.time() - ts > 900 and items:
        l.addWidget(label("历史快照 · 距今超过 15 分钟", "sub"))


class Panel(QWidget):
    def __init__(self, p):
        super().__init__(
            None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
        )
        self.p = p
        self.setWindowTitle("Claude 上下文观察窗")
        self.setStyleSheet(STYLE)
        self.setWindowIcon(QIcon(p.frames[0]))
        self.setFixedSize(704, 584)
        l = QVBoxLayout(self)
        l.setContentsMargins(15, 12, 15, 12)
        l.setSpacing(6)
        self.status = label("正在整理", "sub")
        self.status.setWordWrap(False)
        self.refresh = button("刷新额度", lambda: p.refresh(True))
        self.closeButton = button("关闭  ×", self.hide, "close")
        self.closeButton.setToolTip("关闭观察窗（Esc）")
        self.esc = QShortcut(QKeySequence("Esc"), self)
        self.esc.activated.connect(self.hide)
        self.heading = label("✦  Claude 上下文观察窗", "heading")
        self.heading.setWordWrap(False)
        l.addLayout(
            row(self.heading, None, self.status, self.refresh, self.closeButton)
        )
        self.tabs = QTabWidget()
        l.addWidget(self.tabs)
        self.tabs.currentChanged.connect(
            lambda i: self.heading.setText(
                [
                    "✦  Claude 用量概览",
                    "✦  Claude 上下文观察窗",
                    "✦  Claude 每日统计",
                    "✦  Claude 挂件设置",
                ][i]
            )
        )

        def tab(t):
            w = QWidget()
            self.tabs.addTab(w, t)
            box = QVBoxLayout(w)
            box.setContentsMargins(0, 4, 0, 0)
            box.setSpacing(6)
            return box

        overviewTab = tab("用量概览")
        sc = QScrollArea()
        sc.setWidgetResizable(True)
        overviewTab.addWidget(sc)
        container = QWidget()
        sc.setWidget(container)
        a = QVBoxLayout(container)

        self.source = QComboBox()
        self.source.addItems(
            [
                "Windows · Claude 桌面挂件",
                "Cage CLI · 独立账号快照",
                "Claude Code · 状态栏",
            ]
            if WIN
            else ["Claude Code · 状态栏"] if MAC
            else (["Claude 桌面端 · 当前实例"] if os.getenv("DESK_PROFILE") else [])
            + [f"Cage CLI · 账号 {f.parent.name[-5:]}" for f in accounts()]
            or ["Cage · 暂无账号"]
        )
        self.source.setCurrentIndex(min(p.cfg["source"], self.source.count() - 1))
        self.source.currentIndexChanged.connect(self.switch)
        a.addLayout(row(label("额度来源", "caption"), None, self.source))
        card = QFrame()
        card.setObjectName("card")
        self.q = QVBoxLayout(card)
        self.q.setContentsMargins(18, 12, 18, 14)
        a.addWidget(card)
        self.login = button(
            "登录 Windows 额度组件",
            lambda: subprocess.Popen(
                ["node", OLD / "runtime/control.mjs", "login"], creationflags=0x08000000
            ),
        )
        a.addWidget(self.login)
        self.summary = label("正在整理会话", "sub")
        self.summary.setWordWrap(False)
        r = row(label("最近会话", "caption"), None, self.summary)
        a.addLayout(r)
        stats = QFrame()
        stats.setObjectName("card")
        grid = QHBoxLayout(stats)
        grid.setContentsMargins(18, 13, 16, 13)
        self.numbers = []
        for caption in ("累计 Token", "对话轮次", "缓存命中", "最近上下文"):
            col = QVBoxLayout()
            col.setSpacing(2)
            n = label("—", "num")
            n.setWordWrap(False)
            col.addWidget(n)
            col.addWidget(label(caption, "sub"))
            grid.addLayout(col, 1)
            self.numbers.append(n)
        a.addWidget(stats)
        self.preview = QHBoxLayout()
        faces = QFrame()
        faces.setObjectName("card")
        fl = QVBoxLayout(faces)
        fl.setContentsMargins(12, 10, 12, 10)
        fl.addLayout(row(label("表情预览", "caption"), None, label("点击切换", "sub")))
        fl.addLayout(self.preview)
        a.addWidget(faces)
        for i, name in enumerate(LABELS):
            b = button("", lambda i=i: p.flash(i, 2), "face")
            b.setIcon(QIcon(p.frames[i]))
            b.setIconSize(QSize(54, 54))
            b.setToolTip(name)
            self.preview.addWidget(b)
        self.about = label("", "sub")
        self.about.hide()
        self.recent = label("", "sub")
        a.addWidget(self.recent)
        self.recent.setWordWrap(False)
        a.addStretch()
        c = tab("上下文")
        self.session = QComboBox()
        self.session.setSizeAdjustPolicy(
            QComboBox.AdjustToMinimumContentsLengthWithIcon
        )
        self.session.setMinimumContentsLength(16)
        self.session.setMaximumWidth(950)
        self.session.currentIndexChanged.connect(self.context)
        c.addWidget(self.session)
        area = QScrollArea()
        area.setWidgetResizable(True)
        c.addWidget(area)
        box = QWidget()
        area.setWidget(box)
        self.contextScroll = area
        body = QVBoxLayout(box)
        body.setSpacing(9)
        body.setContentsMargins(9, 9, 9, 9)
        self.overview = QHBoxLayout()
        body.addLayout(self.overview)
        self.detailQuota = section(body)
        self.mix = section(body)
        self.tools = QHBoxLayout()
        body.addLayout(self.tools)
        body.addWidget(label("最重请求   /   TOP 5", "caption"))
        self.steps = table(["时间", "轮次", "总 Token", "输出"])
        self.steps.setFixedHeight(202)
        body.addWidget(self.steps)
        body.addWidget(
            label(
                "Claude Code 主会话记录，不含普通网页聊天。构成按可见字符估算。", "sub"
            )
        )
        d = tab("每日统计")
        d.addWidget(label("近 18 周   /   点击色块看当天明细"))
        grid = QGridLayout()
        grid.setSpacing(3)
        d.addLayout(grid)
        self.cells = []
        for i in range(126):
            b = button("", lambda i=i: self.day(i), "day")
            b.setFixedHeight(14)
            grid.addWidget(b, i % 7, i // 7)
            self.cells.append(b)
        self.detail = label()
        d.addWidget(self.detail)
        self.range = QComboBox()
        self.range.addItems(["近 7 天", "近 14 天", "近 30 天"])
        self.range.currentIndexChanged.connect(self.history)
        d.addWidget(self.range)
        self.daily = table(["日期", "新输入", "写缓存", "读缓存", "输出", "合计"])
        d.addWidget(self.daily)
        s = tab("设置")
        area = QScrollArea()
        area.setWidgetResizable(True)
        s.addWidget(area)
        body = QWidget()
        area.setWidget(body)
        f = QFormLayout(body)
        f.setContentsMargins(20, 16, 20, 16)
        f.setVerticalSpacing(10)
        self.sample = label("", "caption")
        self.sample.setAlignment(Qt.AlignCenter)
        self.sample.setStyleSheet(
            "color:#bd5026;background:#fff7ee;border:1px solid #f3d4bf;border-radius:14px;padding:12px"
        )
        self.sample.setWordWrap(False)
        f.addRow("台词预览", self.sample)
        self.previewText()
        for k, n, lo, hi in [
            ("fontPx", "台词字号 · px", 11, 24),
            ("size", "形象大小 · px", 64, 220),
            ("opacity", "不透明度 · %", 35, 100),
            ("volume", "音量 · %", 0, 100),
            ("bubble", "气泡大小 · %", 65, 160),
            ("delay", "收起秒数 · 0 常驻", 0, 60),
            ("limit", "上下文上限 · 0 自动", 0, 2000000),
        ]:
            spin = QSpinBox()
            spin.setRange(lo, hi)
            spin.setObjectName(k)
            spin.setValue(p.cfg[k])
            spin.valueChanged.connect(lambda v, k=k: p.setting(k, v))
            if k != "limit":
                slider = QSlider(Qt.Horizontal)
                slider.setRange(lo, hi)
                slider.setValue(spin.value())
                slider.valueChanged.connect(spin.setValue)
                spin.valueChanged.connect(slider.setValue)
                spin.setFixedWidth(88)
                f.addRow(n, row(slider, spin))
            else:
                f.addRow(n, spin)
        for k, n in [
            ("notify", "完成播报与待确认提醒"),
            ("strip", "显示紧凑统计栏"),
            ("desktop", "桌面常驻（关闭则跟随 Claude）"),
        ]:
            box = QCheckBox(n)
            box.setChecked(p.cfg[k])
            box.toggled.connect(lambda v, k=k: p.setting(k, v))
            f.addRow(box)
        f.addRow(label("自定义台词 · 每行一句，可用 {today}、{week}、{5h}、{model}"))
        self.lines = QTextEdit()
        self.lines.setPlainText("\n".join(p.cfg["lines"]))
        self.lines.setMinimumHeight(100)
        f.addRow(self.lines)
        f.addRow(
            button(
                "保存台词",
                lambda: p.setting(
                    "lines",
                    [
                        a.strip()
                        for a in self.lines.toPlainText().splitlines()
                        if a.strip()
                    ]
                    or LINES,
                ),
            )
        )
        self.slot = QComboBox()
        self.slot.addItems(LABELS)
        f.addRow("自定义表情", self.slot)
        f.addRow(
            button("选择透明图片", self.replace),
            button("恢复默认立绘", lambda: self.replace(True)),
        )
        f.addRow(
            button(
                "试听按下与松开音效",
                p.previewSound,
            ),
            button("关闭设置", self.hide),
        )
        if MAC:
            f.addRow(button("退出 ClaudeDesk", QApplication.instance().quit))
        if WIN and (ROOT / "runtime/electron.exe").exists():
            f.addRow(button("打开内嵌版 · 需单独登录 Claude 网页", p.openEmbedded))
        self.updateData()

    def previewText(self):
        px = self.p.cfg["fontPx"]
        font = QFont(QApplication.font())
        font.setPixelSize(px)
        font.setBold(True)
        self.sample.setFont(font)
        self.sample.setStyleSheet(
            f"color:#bd5026;background:#fff7ee;border:1px solid #f3d4bf;border-radius:14px;padding:10px;font-size:{px}px;font-weight:bold"
        )
        self.sample.setText(
            "\n".join(
                balanced(
                    SAMPLE,
                    QFontMetricsF(font).horizontalAdvance,
                    min(365, self.p.lineWidth()),
                )
            )
        )

    def replace(self, reset=False):
        imgs = self.p.cfg["images"].copy()
        if reset:
            imgs = {}
        else:
            path = QFileDialog.getOpenFileName(
                self, "选择表情", "", "PNG (*.png *.webp *.jpg)"
            )[0]
            if not path:
                return
            imgs[str(self.slot.currentIndex())] = path
        self.p.setting("images", imgs)
        self.p.loadFrames()
        for i, x in enumerate(self.p.frames):
            self.preview.itemAt(i).widget().setIcon(QIcon(x))

    def switch(self, i):
        self.p.q = ("Claude", 0, [], "正在切换来源…")
        self.p.setting("source", i)
        self.p.refresh(False)

    def updateQuota(self):
        qview(self.q, self.p.q)
        self.drawMeters()
        if hasattr(self.p, "quick") and self.p.quick.isVisible():
            self.p.quick.refresh()
        self.login.setVisible(WIN and not self.p.cfg["source"] and not self.p.q[2])
        self.refresh.setText(
            "正在读取…"
            if self.p.fetching
            else (
                "刷新额度"
                if (WIN and self.p.cfg["source"] != 2)
                or (not WIN and os.getenv("DESK_PROFILE") and not self.p.cfg["source"])
                else "重读快照"
            )
        )
        self.refresh.setEnabled(not self.p.fetching)
        if hasattr(self, "about"):
            trend = read(STATE / "quota-trend.json").get(self.p.q[0], [])
            if trend and trend[-1][0] != self.p.q[1]:
                trend = trend + [[self.p.q[1], self.p.q[2]]]
            self.recent.setText(
                "最近采样   "
                + "     ".join(
                    stamp(t).split()[-1] + "  " + str(round(it[0][1], 1)) + "%"
                    for t, it in trend[-4:]
                    if it
                )
                if self.p.q[2] and len(trend) > 1
                else ""
            )
            self.about.setText(
                "额度来自所选账号。会话统计汇总本机 Claude Code 记录，包含缓存。"
                if WIN
                else "订阅额度来自本机 Claude Code 状态栏。菜单栏可接入或断开采样。" if MAC
                else "当前实例优先显示同一账号较新的记录。主动刷新需要 Windows 端挂件运行。"
            )

    def updateData(self):
        p = self.p
        self.updateQuota()
        self.status.setText(f"{len(p.rows)} 个会话  ·  今日 {p.today()} Token")
        if p.rows:
            item = p.rows[0]
            a, b, c, d = item["total"]
            self.summary.setText(item["model"] + "    ·    " + stamp(item["time"]))
            for cell, value in zip(
                self.numbers,
                [
                    num(a + b + c + d),
                    str(item["turns"]),
                    f"{100*c/max(1,a+b+c):.1f}%",
                    num(item["context"]),
                ],
            ):
                cell.setText(value)
        sel = self.session.currentData() if self.session.currentIndex() > 0 else None
        self.session.blockSignals(True)
        self.session.clear()
        for r in p.rows:
            self.session.addItem(
                f"{stamp(r['time'])}    {r['project'][-24:]}   ·   {r['id'][:6]}",
                r["id"],
            )
        self.session.setCurrentIndex(max(0, self.session.findData(sel)))
        self.session.blockSignals(False)
        self.context()
        self.history()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and e.position().y() < 50:
            self.windowHandle().startSystemMove()

    def drawMeters(self):
        l = self.detailQuota
        clear(l)
        i = self.session.currentIndex()
        r = self.p.rows[i] if 0 <= i < len(self.p.rows) else None
        q = self.p.q
        l.addLayout(
            row(
                label("额度与上下文", "caption"),
                None,
                label(q[0] + "  ·  " + stamp(q[1]), "sub"),
            )
        )
        gauges(l, self.p, r)
        if q[3]:
            l.addWidget(label(q[3], "sub"))
        elif q[1] and time.time() - q[1] > 900:
            l.addWidget(label("历史采样，点击右上角刷新额度", "sub"))

    def context(self, *args):
        i = self.session.currentIndex()
        if i < 0:
            return
        r = self.p.rows[i]
        v = r["total"]
        a, b, readCount, d = v
        clear(self.overview)
        for k, x in [
            ("轮次 / 请求", f"{r['turns']} 轮  {r['count']} 次"),
            ("累计 Token", num(sum(v))),
            ("缓存命中率", f"{100*readCount/max(1,a+b+readCount):.1f}%"),
            ("生成速度", f"{r['speed']} tok/s" if r.get("speed") else "未采样"),
        ]:
            self.overview.addWidget(tile(k, x), 1)
        clear(self.mix)
        self.mix.addLayout(
            row(
                label("上下文构成", "caption"),
                None,
                label("可见日志 · 按字符估算", "sub"),
            )
        )
        obs = r.get("composition", {})
        for key in ("系统事件", "工具", "对话"):
            n = obs.get(key, 0)
            bar(
                self.mix,
                key,
                round(n * 100 / max(1, sum(obs.values())), 1),
                num(n) + " 字符",
            )
        self.drawMeters()
        clear(self.tools)
        for k, values in [
            ("活跃工具", [f"{x} ×{n}" for x, n in r["tools"][:6]]),
            ("已加载技能", r["skills"][:6]),
            ("高频文件", [f"{x} ×{n}" for x, n in r["files"][:6]]),
        ]:
            w = QFrame()
            w.setObjectName("tile")
            vbox = QVBoxLayout(w)
            vbox.addWidget(label(k, "caption"))
            vbox.addWidget(label("\n".join(values) or "暂无记录", "sub"))
            vbox.addStretch()
            self.tools.addWidget(w, 1)
        fill(
            self.steps,
            [(stamp(t), turn, f"{n:,}", f"{out:,}") for n, t, turn, out in r["steps"]],
        )

    def day(self, i):
        day = self.dates[i]
        v = self.p.days.get(day, [0] * 4)
        self.detail.setText(
            f"{day}    合计 {sum(v):,}    ·    输出 {v[3]:,}    ·    缓存读取 {v[2]:,}"
        )

    def history(self, *args):
        self.dates = [
            (dt.date.today() - dt.timedelta(days=i)).isoformat()
            for i in reversed(range(126))
        ]
        for i, b in enumerate(self.cells):
            d = self.dates[i]
            v = sum(self.p.days.get(d, []))
            color = ["#efe9e4", "#f8d5bc", "#eea477", "#d76939", "#903d25"][
                sum(v > x for x in [0, 10000, 100000, 1000000])
            ]
            b.setStyleSheet("background:" + color)
            b.setToolTip(f"{d} · {v:,}")
        self.day(125)
        rows = []
        for d in self.dates[-[7, 14, 30][max(0, self.range.currentIndex())] :][::-1]:
            v = self.p.days.get(d, [0] * 4)
            rows.append([d[5:]] + [num(x) for x in v + [sum(v)]])
        fill(self.daily, rows)


import array, wave, ctypes as ct


class WaveVoice:
    class Header(ct.Structure):
        _fields_ = [
            ("data", ct.c_void_p),
            ("length", ct.c_uint32),
            ("recorded", ct.c_uint32),
            ("user", ct.c_size_t),
            ("flags", ct.c_uint32),
            ("loops", ct.c_uint32),
            ("next", ct.c_void_p),
            ("reserved", ct.c_size_t),
        ]

    def __init__(self, fmt):
        self.lib = ct.windll.winmm
        self.handle = ct.c_void_p()
        import struct

        block = fmt.nchannels * fmt.sampwidth
        form = struct.pack(
            "<HHIIHHH",
            1,
            fmt.nchannels,
            fmt.framerate,
            fmt.framerate * block,
            block,
            fmt.sampwidth * 8,
            0,
        )
        if self.lib.waveOutOpen(ct.byref(self.handle), -1, form, 0, 0, 0):
            raise OSError("Audio device unavailable")
        self.header = None

    def clear(self):
        if self.header is not None:
            self.lib.waveOutReset(self.handle)
            self.lib.waveOutUnprepareHeader(
                self.handle, ct.byref(self.header), ct.sizeof(self.header)
            )
            self.header = None

    def play(self, buf):
        self.clear()
        self.buf = buf
        h = self.Header(ct.addressof(buf), ct.sizeof(buf))
        args = self.handle, ct.byref(h), ct.sizeof(h)
        if self.lib.waveOutPrepareHeader(*args) == 0:
            self.header = h
            self.lib.waveOutWrite(*args)

    def close(self):
        self.clear()
        self.lib.waveOutClose(self.handle)


class Sample:
    _voice = None
    _child = None

    def __init__(self, name):
        self.path = ROOT / "assets" / (name + ".wav")
        self.volume = None
        with wave.open(str(self.path), "rb") as src:
            self.fmt = src.getparams()
            self.raw = array.array("h", src.readframes(src.getnframes()))
        self.setVolume(0.4)

    def setVolume(self, v):
        if self.volume == v:
            return
        self.volume = v
        if WIN:
            pcm = array.array("h", (int(x * v) for x in self.raw)).tobytes()
            self.buf = ct.create_string_buffer(pcm, len(pcm))

    @classmethod
    def stop(cls):
        if cls._voice:
            cls._voice.close()
            cls._voice = None
        if cls._child is not None:
            if cls._child.poll() is None:
                cls._child.kill()
            cls._child = None

    def play(self):
        try:
            if WIN:
                if Sample._voice is None:
                    Sample._voice = WaveVoice(self.fmt)
                Sample._voice.play(self.buf)
            elif MAC:
                self.stop()
                Sample._child = subprocess.Popen(
                    ["/usr/bin/afplay", "-v", str(self.volume), str(self.path)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            else:
                self.stop()
                Sample._child = subprocess.Popen(
                    [
                        "paplay",
                        "--latency-msec=20",
                        "--volume=" + str(int(self.volume ** (1 / 3) * 65536)),
                        str(self.path),
                    ]
                )
        except OSError:
            pass


class VoiceWorker:
    """One replaceable event, shared by both mouse actions."""

    def __init__(self, sounds):
        self.sounds = sounds
        self.cv = threading.Condition()
        self.latest = None
        self.closed = False
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()
        QApplication.instance().aboutToQuit.connect(self.close)

    def submit(self, i):
        with self.cv:
            self.latest = (i, time.monotonic())
            self.cv.notify()

    def run(self):
        if WIN and not TEST:
            try:
                Sample._voice = WaveVoice(self.sounds[0].fmt)
            except OSError:
                pass
        while True:
            with self.cv:
                self.cv.wait_for(lambda: self.latest is not None or self.closed)
                if self.closed:
                    break
                i, when = self.latest
                self.latest = None
            if time.monotonic() - when < 0.09:
                self.sounds[i].play()
        Sample.stop()

    def close(self):
        with self.cv:
            self.closed = True
            self.cv.notify()
        self.thread.join(0.5)
