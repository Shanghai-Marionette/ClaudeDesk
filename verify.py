from ui import *
from PySide6.QtTest import QTest


def check(p, halo):
    try:
        for i in range(80):
            if p.rows and not p.fetching:
                break
            time.sleep(0.18)
            QApplication.processEvents()
            QTest.qWait(20)
        print(
            "host",
            host(),
            "screen",
            p.area,
            "sessions",
            len(p.rows),
            "quota",
            p.q,
            flush=True,
        )
        assert p.rows and not p.fetching
        assert all(not im.isNull() and im.hasAlphaChannel() for im in p.frames)
        p.q = (
            "演示数据",
            time.time(),
            [("5 小时", 65, time.time() + 10200), ("每周", 82, time.time() + 256000)],
            "",
        )
        p.panel.updateQuota()
        p.cfg["desktop"] = True
        p.follow()
        p.open(0)
        time.sleep(0.18)
        QApplication.processEvents()
        QTest.qWait(20)
        QTest.qWait(480)
        for i in range(4):
            p.panel.tabs.setCurrentIndex(i)
            QTest.qWait(120)
            p.panel.grab().save(str(STATE / f"panel{i}.png"))
            print(i, p.panel.size(), p.panel.tabs.currentWidget().size(), flush=True)
        p.panel.range.setCurrentIndex(2)
        assert p.panel.daily.rowCount() == 30
        p.panel.session.setCurrentIndex(1)
        assert p.panel.steps.rowCount() > 0
        assert p.panel.width() <= 704 and p.panel.height() <= 584
        p.panel.tabs.setCurrentIndex(1)
        p.panel.contextScroll.verticalScrollBar().setValue(9999)
        QTest.mouseClick(p.panel.closeButton, Qt.LeftButton)
        QTest.qWait(100)
        assert not p.panel.isVisible()
        p.open(1)
        QTest.qWait(180)
        QTest.keyClick(p.panel, Qt.Key_Escape)
        QTest.qWait(100)
        assert not p.panel.isVisible(), "Escape failed"
        p.open(1)
        p.strip.action()
        assert not p.panel.isVisible()
        print("close / Esc / strip toggle PASS", flush=True)
        p.follow()
        p.quotaPop()
        time.sleep(0.18)
        QApplication.processEvents()
        QTest.qWait(20)
        p.pop.grab().save(str(STATE / "bubble.png"))
        p.grab().save(str(STATE / "pet.png"))
        assert len(p.pop.findChildren(QProgressBar)) == 3
        assert p.mode == 1
        p.cycle()
        assert p.mode == 2
        p.cycle()
        assert not p.mode
        before = p.cfg["fontPx"]
        for size in (11, 16, 24):
            p.cfg["fontPx"] = size
            p.message(SAMPLE, 10)
            QTest.qWait(140)
            print("wrap", size, p.speech.text(), flush=True)
            if size>=16:assert p.speech.text()=="让我先把问题理清楚，\n再陪你拆成小步骤。"
            assert p.speech.text().replace("\n", "") == SAMPLE
            p.pop.grab().save(str(STATE / f"wrap{size}.png"))
        p.message(SAMPLE * 12, 10)
        assert len(p.pages) > 1
        p.nextBubble()
        assert p.pageNo == 1
        p.cfg["fontPx"] = before
        p.hideBubble()
        print("actual sprite geometry", p.geometry(), flush=True)
        assert p.width() == p.height() == p.cfg["size"] + 2 * halo
        p.follow()
        p.place()
        anchor = p.strip.pos()
        for x, y, side in [
            (0, 0.37, "left"),
            (0.35, 0, "top"),
            (1, 0.66, "right"),
            (0.3, 1, "bottom"),
        ]:
            a = p.area.adjusted(-halo, -halo, halo, halo)
            p.move(
                a.x() + round((a.width() - p.width()) * x),
                a.y() + round((a.height() - p.height()) * y),
            )
            p.place()
            assert p.strip.pos() == anchor
            p.dock()
            assert read(STATE / "prefs.json")["edge"] == side
        for i in range(6):
            p.flash(i, 1.0)
            p.tick()
            QTest.qWait(110)
            assert p.frame == i, (i, p.frame)
        from event import record
        from status import capture

        record(
            {
                "hook_event_name": "PermissionRequest",
                "tool_name": "Read",
                "tool_input": {"secret": "never-store"},
            }
        )
        p.activityCheck()
        p.until = 0
        p.tick()
        assert p.frame == 2 and "never-store" not in (STATE / "event.json").read_text()
        record({"hook_event_name": "Stop"})
        p.activityCheck()
        p.tick()
        assert p.frame == 4
        capture(
            {
                "session_id": "test",
                "context_window": {"context_window_size": 1000000},
                "rate_limits": {
                    "five_hour": {
                        "used_percentage": 35,
                        "resets_at": int(time.time()) + 10200,
                    }
                },
            }
        )
        if WIN:
            assert quota(2)[2][0][1] == 65
        p.hideBubble()
        p.clicks = []
        p.cfg["source"] = 2 if WIN else 0
        for i in range(3):
            QTest.mouseClick(p, Qt.LeftButton, pos=p.rect().center())
        assert p.flashID == 4
        assert p.speech.text().split() == DIALOGUE["combo"][0].split(), p.speech.text()
        QTest.qWait(200)
        p.pop.grab().save(str(STATE / "classic.png"))
        print("Triple click dialogue PASS", flush=True)
        p.hideBubble()
        p.q = (
            "演示数据",
            time.time(),
            [("5 小时", 65, time.time() + 10200), ("每周", 82, time.time() + 256000)],
            "",
        )
        QTest.mouseClick(p, Qt.RightButton, pos=p.rect().center())
        assert p.quick.isVisible()
        QTest.qWait(160)
        p.quick.grab().save(str(STATE / "quick.png"))
        p.quick.hide()
        p.open(1)
        assert p.panel.isVisible()
        p.panel.hide()
        for s in p.sounds:
            s.setVolume(0)
            s.play()
            QTest.qWait(210)
        for i in range(50):
            if not p.fetching and not p.scanning:
                break
            time.sleep(0.1)
            QApplication.processEvents()
        p.follow()
        p.show()
        p.raise_()

        class Meter(QObject):
            def eventFilter(self, obj, event):
                if event.type() == QEvent.Paint:
                    times.append(time.perf_counter())
                return False

        times = []
        m = Meter()
        p.installEventFilter(m)
        loop = QEventLoop()
        p.move(p.area.x() + 110, p.area.y() + 280)
        p.dock()
        QTimer.singleShot(2500, loop.quit)
        loop.exec()
        p.removeEventFilter(m)
        gaps = sorted((b - a) * 1000 for a, b in zip(times, times[1:]))
        print(
            "paint count",
            len(times),
            "median ms",
            round(gaps[len(gaps) // 2], 2),
            "p95 ms",
            round(gaps[int(0.95 * len(gaps))], 2),
            "snap",
            p.pos(),
            flush=True,
        )
        assert abs(p.x() + halo - p.area.x()) <= 1
        print("PASS", flush=True)
        QApplication.exit(0)
    except BaseException:
        traceback.print_exc()
        QApplication.exit(1)
