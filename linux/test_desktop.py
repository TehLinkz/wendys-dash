"""Launch the distributed desktop entry through GLib's real desktop-entry parser."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

import gi
gi.require_version("Gio", "2.0")
from gi.repository import Gio

ROOT = Path(__file__).resolve().parent.parent
LAUNCHER = ROOT / "artifacts/WendysDash.desktop"
ENGINE = b"Game_Player.prototype.updateDashing; this._dashing; this.isDashing() ? 1 : 0"
MAP = b"// Synthetic fixture; no game code.\nGame_Player.prototype.isDashing=function(){return false;};\n"

# Substitute only the external dialog command; use the actual embedded patcher,
# filesystem, desktop-entry parser, Bash, Python, auto-detection and backups.
DIALOG = """#!/usr/bin/python3
import json, os, pathlib, sys
args = sys.argv[1:]
if '--menu' in args:
    print(os.environ['WENDYS_TEST_ACTION'])
elif '--msgbox' in args or '--error' in args:
    dest = pathlib.Path(os.environ['WENDYS_TEST_RESULT'])
    temp = dest.with_suffix('.tmp')
    temp.write_text(json.dumps(args))
    temp.replace(dest)
else:
    sys.exit(2)
"""


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="wendys-desktop-")
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.game = self.home / ".local/share/Steam/steamapps/common/Wendy Quest"
        self.target = self.game / "package.nw/js/plugins/MapScene.js"
        self.target.parent.mkdir(parents=True)
        self.target.write_bytes(MAP)
        (self.game / "package.nw/js/rmmz_objects.js").write_bytes(ENGINE)
        (self.target.parent / "InputAdjustments.js").write_bytes(b"// fixture")
        self.bin = self.root / "dialog tools"
        self.bin.mkdir()
        dialog = self.bin / "kdialog"
        dialog.write_text(DIALOG)
        dialog.chmod(0o755)
        # Deliberately rename/move the standalone file; no adjacent .sh is present.
        self.desktop = self.root / "Downloads with spaces" / "Wendy's Dash (100%).desktop"
        self.desktop.parent.mkdir()
        self.desktop.write_bytes(LAUNCHER.read_bytes())
        self.desktop.chmod(0o755)
        self.result = self.root / "result.json"

    def tearDown(self):
        self.temp.cleanup()

    def launch(self, action, missing_python=False):
        if self.result.exists():
            self.result.unlink()
        if missing_python:
            (self.bin / "base64").symlink_to("/usr/bin/base64")
        path = str(self.bin) if missing_python else str(self.bin) + os.pathsep + os.environ["PATH"]
        env = {"HOME": str(self.home), "DISPLAY": ":99", "PATH": path,
               "WENDYS_TEST_ACTION": action, "WENDYS_TEST_RESULT": str(self.result)}
        with patch.dict(os.environ, env):
            info = Gio.DesktopAppInfo.new_from_filename(str(self.desktop))
            self.assertIsNotNone(info, "Desktop entry could not be parsed.")
            self.assertFalse(info.get_boolean("Terminal"))
            self.assertTrue(info.launch([], None))
            deadline = time.monotonic() + 10
            while not self.result.exists() and time.monotonic() < deadline:
                time.sleep(0.05)
        self.assertTrue(self.result.exists(), "Launcher did not show its completion/error dialog.")
        return json.loads(self.result.read_text())

    def test_actual_desktop_launch_applies_and_undoes(self):
        subprocess.run(["desktop-file-validate", str(self.desktop)], check=True)
        message = self.launch("apply")
        self.assertIn("--msgbox", message)
        self.assertIn("Patch installed!", message[-1])
        self.assertIn(b"// BEGIN WENDY_QUEST_HOLD_X_RUN_V1", self.target.read_bytes())
        self.assertEqual(next(self.target.parent.glob("*.before-hold-x-run-*.bak")).read_bytes(), MAP)
        message = self.launch("undo")
        self.assertIn("Patch removed.", message[-1])
        self.assertEqual(self.target.read_bytes(), MAP)

    def test_missing_python_shows_error_and_does_not_patch(self):
        message = self.launch("apply", missing_python=True)
        self.assertIn("--error", message)
        self.assertIn("needs Python 3", message[-1])
        self.assertEqual(self.target.read_bytes(), MAP)
        self.assertFalse(list(self.target.parent.glob("*.bak")))


if __name__ == "__main__":
    unittest.main(verbosity=2)

