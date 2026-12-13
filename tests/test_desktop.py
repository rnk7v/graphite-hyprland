# SPDX-License-Identifier: CC0-1.0
from contextlib import suppress
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import unittest

import manage


# Run desktop entry points with fake GUI, capture, and power commands.
COMMANDS = r'''
import ctypes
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
    elif args == ["-j", "cursorpos"]:
        print(json.dumps({
            "x": int(os.environ.get("CURSOR_X", "50")),
            "y": int(os.environ.get("CURSOR_Y", "50")),
        }))
    elif args == ["-j", "layers"]:
        print(json.dumps({
            "eDP-1": {"levels": {"3": [{
                "namespace": "graphite-wifi", "x": 10, "y": 10, "w": 240, "h": 300,
            }]}}
        }))
    elif len(args) == 2 and args[0] == "eval":
        if "graphiteWifiDismissBind = hl.bind" in args[1] and "set_enabled(true)" in args[1]:
            (root / "dismiss-bind").write_text("1")
        elif "graphiteWifiDismissBind:set_enabled(false)" in args[1]:
            (root / "dismiss-bind").write_text("0")
        else:
            sys.exit(1)
        print("ok")
    elif args == ["dispatch", "hl.dsp.exit()"]:
        print("rejected" if os.environ.get("REJECT_LOGOUT") else "ok")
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
    if os.environ.get("BLOCK_REGION"):
        (root / "selector-pid").write_text(str(os.getpid()))
        signal.pause()
    if os.environ.get("CANCEL_REGION"):
        sys.exit(1)
    print("15,30 200x150")
elif name == "grim":
    if os.environ.get("FAIL_CAPTURE"):
        sys.exit(1)
    if args[-1] == "-":
        sys.stdout.buffer.write(b"captured image")
    else:
        Path(args[-1]).write_bytes(b"captured image")
elif name == "wl-copy":
    if os.environ.get("FAIL_COPY"):
        sys.exit(1)
    for fd in Path("/proc/self/fd").iterdir():
        try:
            target = fd.readlink()
        except FileNotFoundError:
            continue
        assert target.name != "freeze.lock", "clipboard owner inherited the capture lock"
    (root / "clipboard").write_bytes(sys.stdin.buffer.read())
elif name == "cliphist":
    if args[-1] == "list":
        print("1\tselected item")
    elif args[-1] == "decode":
        sys.stdin.read()
        sys.stdout.buffer.write(b"decoded item")
        if os.environ.get("FAIL_DECODE"):
            sys.exit(1)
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
    if "Disconnect Wi-Fi? " in args or "Log out?: " in args:
        wanted = os.environ.get("CHOOSE_CONFIRM", "Cancel")
    (root / "menu").write_text("\n".join(choices))
    if os.environ.get("BLOCK_FUZZEL"):
        (root / "fuzzel-pid").write_text(str(os.getpid()))
        signal.pause()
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
    elif "connect" in args and os.environ.get("FAIL_WIFI_CONNECT"):
        sys.exit(1)
elif name == "zenity":
    print(root / "wallpaper 'local'.png")
elif name == "hyprpicker":
    (root / "picker-pid").write_text(str(os.getpid()))
    signal.pause()
elif name == "wf-recorder":
    if os.environ.get("FAIL_RECORD"):
        sys.exit(2)
    def finish(_signal, _frame):
        Path(args[args.index("-f") + 1]).write_bytes(b"recorded video")
        sys.exit(0)
    (root / "recording-started").touch()
    time.sleep(float(os.environ.get("RECORD_DELAY", "0")))
    signal.signal(signal.SIGINT, finish)
    (root / "recording-ready").touch()
    signal.pause()
elif name == "waybar":
    ctypes.CDLL(None).prctl(15, b"waybar", 0, 0, 0)
    def visibility(signum, _frame):
        (root / "bar-visibility").write_text("show" if signum == signal.SIGUSR1 else "hide")
    signal.signal(signal.SIGUSR1, visibility)
    signal.signal(signal.SIGUSR2, visibility)
    while True:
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
                        "wf-recorder", "systemctl", "hyprlock", "pactl", "nmcli", "foot", "thunar", "waybar",
                        "dbus-update-activation-environment", "hyprpolkitagent", "mako",
                        "hypridle", "wl-paste", "cliphist"):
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
                 if call[0] in ("dbus-update-activation-environment", "systemctl", "hyprpolkitagent", "mako")]
        environment, agent = calls
        self.assertEqual(environment[:3], ["dbus-update-activation-environment", "--systemd", "WAYLAND_DISPLAY"])
        self.assertEqual(agent, ["systemctl", "--user", "start", "graphite-session.target"])
        deadline = time.monotonic() + 3
        while not (self.root / "bar-visibility").exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        pidfile = self.root / "graphite-test-instance/bar.pid"
        if pidfile.exists():
            os.kill(int(pidfile.read_text().split()[0]), signal.SIGTERM)

    def test_rejected_native_logout_restarts_managed_auth_agent(self):
        result = subprocess.run([self.desktop, "session"], timeout=5, capture_output=True,
                                env={**self.env, "CHOOSE": "Log out", "REJECT_LOGOUT": "1",
                                     "CHOOSE_CONFIRM": "Confirm"})
        self.assertEqual(result.returncode, 1)
        calls = self.calls()
        stop = calls.index(["systemctl", "--user", "stop", "hyprpolkitagent.service"])
        logout = calls.index(["hyprctl", "dispatch", "hl.dsp.exit()"])
        start = calls.index(["systemctl", "--user", "--no-block", "start", "hyprpolkitagent.service"])
        self.assertLess(stop, logout)
        self.assertLess(logout, start)

    def test_waybar_reorders_requests_and_recovers_without_signaling_other_processes(self):
        runtime = self.root / "graphite-test-instance"
        runtime.mkdir(mode=0o700)
        pidfile = runtime / "bar.pid"
        actual_start = Path(f"/proc/{os.getpid()}/stat").read_text().rsplit(") ", 1)[1].split()[19]
        pidfile.write_text(f"{os.getpid()} {actual_start}\n")
        visibility = self.root / "bar-visibility"
        children = set()

        def request(number, state):
            subprocess.run([self.desktop, "bar-request", str(number), state], check=True,
                           env=self.env, timeout=6)
            pid = int(pidfile.read_text().split()[0])
            if pid != os.getpid():
                children.add(pid)
            return pid

        def visible_as(expected):
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                if visibility.exists() and visibility.read_text() == expected:
                    return
                time.sleep(0.01)
            self.fail(f"Waybar did not switch to {expected}")

        try:
            first = request(2, "hide")
            self.assertNotEqual(first, os.getpid())
            visible_as("hide")
            self.assertEqual(request(1, "show"), first)
            self.assertEqual((runtime / "bar.request").read_text(), "2 hide\n")
            self.assertEqual(request(3, "show"), first)
            visible_as("show")
            os.kill(first, signal.SIGTERM)
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                proc = Path(f"/proc/{first}/stat")
                try:
                    if proc.read_text().rsplit(") ", 1)[1].startswith("Z "):
                        break
                except FileNotFoundError:
                    break
                time.sleep(0.01)
            self.assertNotEqual(request(4, "hide"), first)
            visible_as("hide")
            self.run_action("bar")
            visible_as("show")
            self.run_action("bar")
            visible_as("hide")
        finally:
            for child in children:
                with suppress(ProcessLookupError):
                    os.kill(child, signal.SIGTERM)

    def test_quick_settings_uses_compact_menu(self):
        self.run_action("settings", CHOOSE="Solid background")
        entries = (self.root / "menu").read_text().splitlines()
        self.assertEqual(entries[:5], ["Wi-Fi", "Bluetooth", "Sound", "Brightness", "Power profile"])
        self.assertIn("Toggle keep awake", entries)
        self.assertNotIn("System settings", entries)
        self.assertIn(["awww", "kill", "--namespace", "graphite"], self.calls())

    def test_screenshot_copies_and_saves_to_xdg_path(self):
        self.run_action("screenshot-save")
        screenshot, = (self.root / "Output PICTURES/Screenshots").glob("*.png")
        self.assertEqual(screenshot.read_bytes(), b"captured image")
        self.assertEqual((self.root / "clipboard").read_bytes(), b"captured image")
        grim, = [call for call in self.calls() if call[0] == "grim"]
        self.assertEqual(grim[1:3], ["-o", "External Output"])

    def test_failed_screenshot_and_region_keep_previous_clipboard(self):
        clipboard = self.root / "clipboard"
        clipboard.write_bytes(b"previous clipboard contents")
        for action in ("screenshot", "screenshot-save", "region"):
            with self.subTest(action=action):
                result = subprocess.run([self.desktop, action], env={**self.env, "FAIL_CAPTURE": "1"},
                                        capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(clipboard.read_bytes(), b"previous clipboard contents")
        self.assertNotIn("wl-copy", [call[0] for call in self.calls()])
        self.assertFalse(list(self.root.rglob("*.png")))

    def test_saved_screenshot_survives_clipboard_failure(self):
        result = subprocess.run([self.desktop, "screenshot-save"], env={**self.env, "FAIL_COPY": "1"},
                                capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"Screenshot saved to", result.stderr)
        screenshot, = self.root.rglob("*.png")
        self.assertEqual(screenshot.read_bytes(), b"captured image")

    def test_clipboard_decode_failure_keeps_previous_item(self):
        clipboard = self.root / "clipboard"
        clipboard.write_bytes(b"previous clipboard contents")
        result = subprocess.run([self.desktop, "clipboard"], env={**self.env, "FAIL_DECODE": "1"},
                                capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(clipboard.read_bytes(), b"previous clipboard contents")
        self.run_action("clipboard")
        self.assertEqual(clipboard.read_bytes(), b"decoded item")
        self.assertFalse(list(self.root.glob("graphite-clipboard.*")))

    def test_frozen_region_copies_capture_and_cleans_up(self):
        self.run_action("region", CANCEL_REGION="1")
        self.assertFalse((self.root / "clipboard").exists())
        self.run_action("region")
        self.assertEqual((self.root / "clipboard").read_bytes(), b"captured image")
        self.assertIn(["hyprpicker", "--render-inactive", "--no-zoom"], self.calls())
        grim, = [call for call in self.calls() if call[0] == "grim"]
        self.assertEqual(grim[1:3], ["-g", "15,30 200x150"])
        self.assertFalse(list(self.root.rglob("freeze.*.png")))

    def test_terminating_frozen_region_releases_picker_and_capture_lock(self):
        process = subprocess.Popen([self.desktop, "region"], env={**self.env, "BLOCK_REGION": "1"},
                                   start_new_session=True)
        try:
            paths = [self.root / name for name in ("picker-pid", "selector-pid")]
            for _ in range(100):
                if all(path.exists() and path.stat().st_size for path in paths):
                    break
                time.sleep(0.025)
            else:
                self.fail("Selector did not start")
            pids = [int(path.read_text()) for path in paths]
            process.terminate()
            self.assertEqual(process.wait(timeout=3), 143)
            for pid in pids:
                self.assertFalse(Path(f"/proc/{pid}").exists())
            self.assertFalse(any(path.is_dir() for path in self.root.rglob("freeze.*")))
            self.run_action("region")
            self.assertEqual((self.root / "clipboard").read_bytes(), b"captured image")
        finally:
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)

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

    def test_recorder_finalizes_when_supervisor_is_terminated(self):
        process = subprocess.Popen([self.desktop, "record-screen"], env=self.env, start_new_session=True)
        try:
            for _ in range(100):
                if (self.root / "recording-ready").exists() and list(self.root.glob("graphite-*/recorder.pid")):
                    break
                time.sleep(0.025)
            else:
                self.fail("Recorder did not become ready")
            process.terminate()
            self.assertEqual(process.wait(timeout=5), 143)
            recording, = self.root.rglob("*.mp4")
            self.assertEqual(recording.read_bytes(), b"recorded video")
            self.assertFalse(list(self.root.glob("graphite-*/recorder.pid")))
        finally:
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)

    def test_failed_recorder_removes_empty_output_and_pid_file(self):
        result = subprocess.run([self.desktop, "record-screen"], env={**self.env, "FAIL_RECORD": "1"},
                                capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(list(self.root.rglob("*.mp4")))
        self.assertFalse(list(self.root.rglob("recorder.pid")))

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

    def test_terminal_launches_foot_with_the_graphite_config(self):
        self.run_action("terminal")
        foot, = self.calls()
        self.assertEqual(foot, ["foot", "--config", str(manage.REPO / "config/foot/foot.ini"),
                                "--", str(self.desktop), "shell"])

    def test_panel_wifi_lists_cached_networks_and_selects_access_point_by_index(self):
        subprocess.run([self.desktop, "panel", "network"], env={**self.env, "CHOOSE": r"Cafe: North\hall  ·  55%"},
                       check=True, timeout=8)
        calls = self.calls()
        scan, = [call for call in calls if "list" in call]
        self.assertEqual(scan[-2:], ["--rescan", "no"])
        chooser, = [call for call in calls if call[0] == "fuzzel"]
        self.assertIn("top-right", chooser)
        self.assertIn("on-demand", chooser)
        self.assertIn("--no-exit-on-keyboard-focus-loss", chooser)
        self.assertIn("graphite-wifi", chooser)
        self.assertEqual(chooser[chooser.index("--y-margin") + 1], "30")
        self.assertEqual(chooser[chooser.index("--width") + 1], "40")
        self.assertIn("--horizontal-pad", chooser)
        self.assertEqual((self.root / "dismiss-bind").read_text(), "0")
        bind_calls = [call for call in calls if call[0] == "hyprctl" and call[1:2] == ["eval"]]
        self.assertEqual(len(bind_calls), 2)
        self.assertIn("non_consuming = true", bind_calls[0][2])
        self.assertIn("graphiteWifiDismissBind:set_enabled(false)", bind_calls[1][2])
        connect, = [call for call in calls if "connect" in call]
        self.assertEqual(connect[-3:], ["22:33:44:55:66:77", "ifname", "wlan0"])
        rows = (self.root / "menu").read_text().splitlines()
        self.assertTrue(rows[0].startswith("Connected · Main"))
        self.assertFalse(any("28%" in row for row in rows))
        self.assertTrue(any("90%  ·  Open" in row for row in rows))

    def test_panel_wifi_button_toggles_open_menu_closed(self):
        env = {**self.env, "BLOCK_FUZZEL": "1"}
        process = subprocess.Popen([self.desktop, "panel", "network"], env=env, start_new_session=True)
        try:
            runtime = self.root / "graphite-test-instance"
            pid_file = runtime / "wifi-menu.pid"
            fake_pid_file = self.root / "fuzzel-pid"
            for _ in range(100):
                if pid_file.exists() and fake_pid_file.exists():
                    break
                time.sleep(0.025)
            else:
                self.fail("Wi-Fi menu did not start")

            fuzzel_pid = int(pid_file.read_text())
            subprocess.run([self.desktop, "panel", "network"], env=env, check=True, timeout=5)
            self.assertEqual(process.wait(timeout=5), 0)
            self.assertFalse(Path(f"/proc/{fuzzel_pid}").exists())
            self.assertFalse(pid_file.exists())
            self.assertEqual((self.root / "dismiss-bind").read_text(), "0")
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)

    def test_wifi_outside_click_dismisses_but_inside_click_does_not(self):
        runtime = self.root / "graphite-test-instance"
        runtime.mkdir(mode=0o700)
        sleeper = subprocess.Popen(["sleep", "30"])
        try:
            (runtime / "wifi-menu.pid").write_text(f"{sleeper.pid}\n")
            inside = subprocess.run(
                ["python3", self.desktop.parent / "wifi", "--dismiss"],
                env={**self.env, "CURSOR_X": "50", "CURSOR_Y": "50"}, timeout=5,
            )
            self.assertEqual(inside.returncode, 0)
            self.assertIsNone(sleeper.poll())

            outside = subprocess.run(
                ["python3", self.desktop.parent / "wifi", "--dismiss"],
                env={**self.env, "CURSOR_X": "500", "CURSOR_Y": "500"}, timeout=5,
            )
            self.assertEqual(outside.returncode, 0)
            self.assertEqual(sleeper.wait(timeout=5), -signal.SIGTERM)
        finally:
            if sleeper.poll() is None:
                sleeper.terminate()
                sleeper.wait(timeout=5)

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

    def test_wifi_connection_errors_return_failure(self):
        env = {**self.env, "FAIL_WIFI_CONNECT": "1", "CHOOSE": "Cafe:"}
        result = subprocess.run([self.desktop, "network"], env=env, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"Wi-Fi connection failed", result.stdout)
        result = subprocess.run([self.desktop, "wifi-auth", "22:33:44:55:66:77", "wlan0"],
                                env=env, input=b"\n", capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 1)
