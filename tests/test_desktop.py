# SPDX-License-Identifier: CC0-1.0
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

import manage


# Run desktop entry points with fake GUI, capture, and power commands.
COMMANDS = r'''
import json
import os
from pathlib import Path
import signal
import sys
import time

name = Path(sys.argv[0]).name
args = sys.argv[1:]
root = Path(os.environ["TEST_ROOT"])
with (root / "calls").open("a") as calls:
    print(json.dumps([name, *args]), file=calls)

if name == "hyprctl":
    if args == ["-j", "locked"]:
        print(json.dumps({"locked": (root / "locked").exists()}))
    else:
        print('{"monitor": "External Output"}')
elif name == "hyprlock":
    if os.environ.get("LOCK_FAIL"):
        sys.exit(1)
    (root / "locked").touch()
elif name == "pactl":
    print("test-sink")
elif name == "xdg-user-dir":
    print(root / ("Output " + args[0]))
elif name == "slurp":
    if os.environ.get("CANCEL_REGION"):
        sys.exit(1)
    print("15,30 200x150")
elif name == "grim":
    if args[-1] == "-":
        sys.stdout.buffer.write(b"captured image")
    else:
        Path(args[-1]).write_bytes(b"captured image")
elif name == "wl-copy":
    for fd in Path("/proc/self/fd").iterdir():
        try:
            target = fd.readlink()
        except FileNotFoundError:
            continue
        assert target.name != "freeze.lock", "clipboard owner inherited the capture lock"
    (root / "clipboard").write_bytes(sys.stdin.buffer.read())
elif name == "tesseract":
    print("Captured text")
elif name == "trans":
    (root / "sent").write_bytes(sys.stdin.buffer.read())
    print("Translated text")
elif name == "fuzzel":
    if "--dmenu" not in args:
        sys.exit(0)
    choices = sys.stdin.read().splitlines()
    wanted = os.environ.get("CHOOSE", "")
    if "Disconnect Wi-Fi? " in args:
        wanted = os.environ.get("CHOOSE_CONFIRM", "Cancel")
    (root / "menu").write_text("\n".join(choices))
    if "--index" in args:
        chosen = next((i for i, line in enumerate(choices) if wanted and line.startswith(wanted)), None)
        if chosen is None:
            sys.exit(1)
        print(chosen)
    else:
        print(wanted if wanted in choices else choices[0])
elif name == "nmcli":
    if args[-2:] == ["radio", "wifi"]:
        print(os.environ.get("WIFI_RADIO", "enabled"))
    elif "list" in args:
        print(r"*:" + r"Main:11\:22\:33\:44\:55\:66:79:WPA2:wlan0")
        print(r":Cafe\: North\\hall:22\:33\:44\:55\:66\:77:55:WPA3:wlan0")
        print(r":Cafe\: North\\hall:22\:33\:44\:55\:66\:88:28:WPA3:wlan0")
        print(r":Cafe\: North\\hall:22\:33\:44\:55\:66\:99:90::wlan0")
        print(r"::22\:33\:44\:55\:66\:00:50:WPA2:wlan0")
elif name == "zenity":
    print(root / "wallpaper 'local'.png")
elif name == "hyprpicker":
    signal.pause()
elif name == "wf-recorder":
    def finish(_signal, _frame):
        Path(args[args.index("-f") + 1]).write_bytes(b"recorded video")
        sys.exit(0)
    (root / "recording-started").touch()
    time.sleep(float(os.environ.get("RECORD_DELAY", "0")))
    signal.signal(signal.SIGINT, finish)
    (root / "recording-ready").touch()
    signal.pause()
'''


class DesktopTests(unittest.TestCase):
    def setUp(self):
        scratch = manage.REPO / ".test"
        scratch.mkdir(exist_ok=True)
        temp = tempfile.TemporaryDirectory(prefix="Desktop ' ", dir=scratch)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        commands = self.root / "bin"
        commands.mkdir()
        runner = commands / "mock"
        runner.write_text("#!/usr/bin/env python3\n" + COMMANDS)
        runner.chmod(0o755)
        for command in ("hyprctl", "xdg-user-dir", "slurp", "grim", "wl-copy", "tesseract",
                        "trans", "fuzzel", "zenity", "awww", "hyprpicker", "notify-send",
                        "wf-recorder", "systemctl", "hyprlock", "pactl", "nmcli", "kitty",
                        "dbus-update-activation-environment", "hyprpolkitagent", "mako",
                        "hypridle", "wl-paste"):
            (commands / command).symlink_to(runner)
        self.env = {
            "HOME": str(self.root),
            "PATH": f"{commands}:/usr/bin",
            "TEST_ROOT": str(self.root),
            "XDG_RUNTIME_DIR": str(self.root),
            "XDG_STATE_HOME": str(self.root / "state"),
            "HYPRLAND_INSTANCE_SIGNATURE": "test-instance",
        }
        self.desktop = manage.REPO / "config/graphite/bin/desktop"

    def run_action(self, action, **env):
        subprocess.run([self.desktop, action], env={**self.env, **env}, check=True, timeout=8)

    def calls(self):
        return [json.loads(line) for line in (self.root / "calls").read_text().splitlines()]

    def test_start_imports_wayland_before_starting_one_managed_auth_agent(self):
        self.run_action("start", WAYLAND_DISPLAY="wayland-test")
        self.run_action("start", WAYLAND_DISPLAY="wayland-test")
        calls = [call for call in self.calls()
                 if call[0] in ("dbus-update-activation-environment", "systemctl", "hyprpolkitagent")]
        environment, agent = calls
        self.assertEqual(environment[:3], ["dbus-update-activation-environment", "--systemd", "WAYLAND_DISPLAY"])
        self.assertEqual(agent, ["systemctl", "--user", "start", "hyprpolkitagent.service"])

    def test_screenshot_copies_and_saves_to_xdg_path(self):
        self.run_action("screenshot-save")
        screenshot, = (self.root / "Output PICTURES/Screenshots").glob("*.png")
        self.assertEqual(screenshot.read_bytes(), b"captured image")
        self.assertEqual((self.root / "clipboard").read_bytes(), b"captured image")
        grim, = [call for call in self.calls() if call[0] == "grim"]
        self.assertEqual(grim[1:3], ["-o", "External Output"])

    def test_frozen_region_copies_capture_and_cleans_up(self):
        self.run_action("region", CANCEL_REGION="1")
        self.assertFalse((self.root / "clipboard").exists())
        self.run_action("region")
        self.assertEqual((self.root / "clipboard").read_bytes(), b"captured image")
        self.assertIn(["hyprpicker", "--render-inactive", "--no-zoom"], self.calls())
        self.assertIn(["grim", "-g", "15,30 200x150", "-"], self.calls())

    def test_ocr_cancel_and_confirmed_translation(self):
        self.run_action("ocr", CANCEL_REGION="1")
        self.assertFalse((self.root / "clipboard").exists())
        self.run_action("ocr")
        self.assertEqual((self.root / "clipboard").read_bytes(), b"Captured text")
        self.run_action("translate", CHOOSE="Cancel")
        self.assertFalse((self.root / "sent").exists())
        self.run_action("translate", CHOOSE="Confirm")
        self.assertEqual((self.root / "sent").read_bytes(), b"Captured text\n")
        self.assertEqual((self.root / "clipboard").read_bytes(), b"Translated text")
        self.assertFalse(list(self.root.glob("graphite-ocr.*")))

    def test_shutdown_requires_confirmation(self):
        self.run_action("poweroff", CHOOSE="Cancel")
        self.assertNotIn(["systemctl", "poweroff"], self.calls())
        self.run_action("poweroff", CHOOSE="Confirm")
        self.assertIn(["systemctl", "poweroff"], self.calls())

    def test_wallpaper_persists_and_can_be_cleared(self):
        wallpaper = self.root / "wallpaper 'local'.png"
        wallpaper.touch()
        state = self.root / "state/graphite-desktop/wallpaper"
        self.run_action("wallpaper")
        self.assertEqual(state.read_text(), str(wallpaper) + "\n")
        self.assertIn(["awww", "img", "--namespace", "graphite", "--transition-type",
                       "none", "--resize", "crop", str(wallpaper)], self.calls())
        self.run_action("clear-wallpaper")
        self.assertFalse(state.exists())
        self.assertIn(["awww", "kill", "--namespace", "graphite"], self.calls())

    def test_recording_toggle_waits_for_signal_handler_and_uses_pulse_monitor(self):
        process = subprocess.Popen([self.desktop, "record-audio"], env={**self.env, "RECORD_DELAY": "0.5"})
        try:
            for _ in range(100):
                if (self.root / "recording-started").exists() and list(self.root.glob("graphite-*/recorder.pid")):
                    break
                if process.poll() is not None:
                    self.fail("Recorder exited before the stop action")
                time.sleep(0.025)
            else:
                self.fail("Recorder did not become ready")
            self.run_action("record-audio")
            self.assertEqual(process.wait(timeout=5), 0)
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
        recording, = (self.root / "Output VIDEOS/Recordings").glob("*.mp4")
        self.assertEqual(recording.read_bytes(), b"recorded video")
        self.assertFalse(list(self.root.glob("graphite-*/recorder.pid")))

        recorded, = [call for call in self.calls() if call[0] == "wf-recorder"]
        self.assertEqual(recorded[-4:], ["-o", "External Output", "--audio-backend=pulse",
                                        "--audio=test-sink.monitor"])

    def test_suspend_checks_lock_first(self):
        self.run_action("suspend")
        calls = self.calls()
        locker = next(i for i, call in enumerate(calls) if call[0] == "hyprlock")
        suspend = calls.index(["systemctl", "suspend"])
        self.assertIn(["hyprctl", "-j", "locked"], calls[locker + 1:suspend])

    def test_suspend_stops_on_lock_failure(self):
        result = subprocess.run([self.desktop, "suspend"], env={**self.env, "LOCK_FAIL": "1"},
                                capture_output=True, text=True, timeout=8)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("did not confirm the screen lock", result.stderr)
        self.assertNotIn(["systemctl", "suspend"], self.calls())

    def test_terminal_uses_a_separate_opaque_instance_group(self):
        self.run_action("terminal")
        kitty, = self.calls()
        self.assertIn("graphite-opaque-test-instance", kitty)
        self.assertIn("background_opacity=1", kitty)
        self.assertIn("dynamic_background_opacity=no", kitty)

    def test_panel_wifi_lists_cached_networks_and_selects_access_point_by_index(self):
        subprocess.run([self.desktop, "panel", "network"], env={**self.env, "CHOOSE": r"Cafe: North\hall  ·  55%"},
                       check=True, timeout=8)
        calls = self.calls()
        scan, = [call for call in calls if "list" in call]
        self.assertEqual(scan[-2:], ["--rescan", "no"])
        chooser, = [call for call in calls if call[0] == "fuzzel"]
        self.assertIn("top-right", chooser)
        self.assertIn("on-demand", chooser)
        connect, = [call for call in calls if "connect" in call]
        self.assertEqual(connect[-3:], ["22:33:44:55:66:77", "ifname", "wlan0"])
        rows = (self.root / "menu").read_text().splitlines()
        self.assertTrue(rows[0].startswith("Connected · Main"))
        self.assertFalse(any("28%" in row for row in rows))
        self.assertTrue(any("90%  ·  Open" in row for row in rows))

    def test_wifi_cancel_is_passive_and_enabling_works_without_scan(self):
        self.run_action("network", CHOOSE="Connected")
        self.assertFalse(any("connect" in call for call in self.calls()))
        (self.root / "calls").unlink()
        self.run_action("network", CHOOSE="Turn Wi-Fi off")
        self.assertFalse(any(call[-3:] == ["radio", "wifi", "off"] for call in self.calls()))
        (self.root / "calls").unlink()
        self.run_action("network", WIFI_RADIO="disabled", CHOOSE="Turn Wi-Fi on")
        self.assertFalse(any("--rescan" in call for call in self.calls()))
        self.assertIn(["nmcli", "--wait", "5", "radio", "wifi", "on"], self.calls())
