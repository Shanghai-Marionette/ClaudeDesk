"""Offline regression tests. No real accounts, settings or projects are accessed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import macos


class MacTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, {"CLAUDE_DESK_STATE": temp.name, "CLAUDE_CONFIG_DIR": temp.name})
        env.start()
        self.addCleanup(env.stop)

    def test_frontmost_window_in_points(self):
        first = dict(kCGWindowOwnerName="Claude", kCGWindowOwnerPID=111,
                     kCGWindowBounds=dict(X=-1500, Y=36, Width=802, Height=591))
        other = dict(first, kCGWindowBounds=dict(X=0, Y=0, Width=1900, Height=970))
        windows = [dict(first, kCGWindowLayer=15), dict(first, kCGWindowOwnerName="Notes"),
                   dict(first, kCGWindowAlpha=0), dict(first, kCGWindowIsOnscreen=False),
                   dict(first, kCGWindowBounds={}), dict(first, kCGWindowBounds=dict(X=1,Y=4,Width=40,Height=50))]
        self.assertIsNone(macos.select_window(windows, 111, 222))
        self.assertIsNone(macos.select_window(None, 111, 222))
        windows.extend([first, other])
        for pid in (111, 222, 333):
            self.assertEqual(macos.select_window(windows, pid, 222),
                             ((-1500, 36, 802, 591), pid != 333))

    def test_status_line_no_takeover(self):
        path = self.root / "settings.json"
        command = "'/path with space/ClaudeDesk' --mac-status"
        initial = {"theme": "dark", "statusLine": {"command": "mine"}}
        path.write_text(json.dumps(initial))
        with self.assertRaises(ValueError):
            macos.configure(path, command)
        macos.configure(path, command, True)
        self.assertEqual(json.loads(path.read_text()), initial)
        del initial["statusLine"]
        path.write_text(json.dumps(initial))
        macos.configure(path, command)
        macos.configure(path, command)
        self.assertEqual(len(list(self.root.glob("*.bak"))), 1)
        self.assertEqual(json.loads(path.read_text(encoding="utf8"))["statusLine"]["command"], command)
        macos.configure(path, command, True)
        self.assertEqual(json.loads(path.read_text(encoding="utf8")), initial)
        path.write_text("{")
        with self.assertRaises(ValueError):
            macos.configure(path, command)
        self.assertEqual(path.read_text(), "{")

    def test_electron_can_refresh_twice(self):
        project = self.root / "projects" / "private-name"
        project.mkdir(parents=True)
        record = dict(type="assistant", timestamp="2026-01-01T12:00:00Z",
                      message=dict(model="demo", id="demo", content=[],
                                   usage={"input_tokens": 777}))
        (project / "session.jsonl").write_text(json.dumps(record) + "\n")
        env = dict(os.environ, HOME=str(self.root), USERPROFILE=str(self.root),
                   LOCALAPPDATA=str(self.root), DESK_PROFILE="")
        proc = subprocess.run([sys.executable, "electron/bridge.py"], env=env,
                              input=b'{}\n{}\n', stdout=subprocess.PIPE, check=True)
        first, second = [json.loads(s) for s in proc.stdout.splitlines()]
        for response in (first, second):
            self.assertNotIn("error", response)
            self.assertEqual(response["rows"][0]["context"], 777)
            self.assertEqual(list(response["days"].values()), [[777, 0, 0, 0]])
            for key in ("id", "project", "files", "skills", "days"):
                self.assertNotIn(key, response["rows"][0])

    def test_quota_from_status_only(self):
        import data
        sample = dict(session_id="test", hidden_text="omit-me",
                      context_window={"used_percentage": 38, "context_window_size": 200000},
                      rate_limits={"five_hour":{"used_percentage":24},"seven_day":{"used_percentage":49}})
        with patch.object(data, "MAC", True), patch.object(data, "STATE", self.root):
            self.assertFalse(data.quota()[2])
            proc = subprocess.run([sys.executable, "status.py"], input=json.dumps(sample).encode(),
                                  stdout=subprocess.PIPE, check=True)
            self.assertIn(b"38%", proc.stdout)
            self.assertEqual([r[1] for r in data.quota(refresh=True)[2]], [76, 51])
            self.assertNotIn("omit-me", (self.root/"status.json").read_text())
            with patch.object(data, "HOME", self.root):
                self.assertEqual(data.scan({}), ([], {}))


if __name__ == "__main__":
    unittest.main()
