# SPDX-License-Identifier: CC0-1.0
import contextlib
import io
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import manage


class InstallationTests(unittest.TestCase):
    def setUp(self):
        work = manage.REPO / ".test"
        work.mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="Install ' and space ", dir=work)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.config = self.root / "user config"
        self.state = self.root / "other state"
        self.data = self.root / "user data"
        environment = {
            "PATH": os.environ["PATH"],
            "HOME": str(self.home),
            "XDG_CONFIG_HOME": str(self.config),
            "XDG_STATE_HOME": str(self.state),
            "XDG_DATA_HOME": str(self.data),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        self.addCleanup(patch.stopall)
        patch.dict(os.environ, environment, clear=True).start()
        self.original = self.config / "foot/foot.ini"

    def invoke(self, command="install", *args, ok=True, absolute=True):
        path = manage.REPO / f"{command}.sh"
        if not absolute:
            path = Path(os.path.relpath(path, self.root))
        result = subprocess.run([str(path), *args], cwd=self.root, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        return result.stdout

    def create_original(self):
        self.original.parent.mkdir(parents=True)
        self.original.write_text("original\n")
        self.original.chmod(0o640)

    def test_dry_run_is_read_only(self):
        output = self.invoke("install", "--dry-run", "--with", "laptop")
        self.assertIn("/usr/bin/sudo /usr/bin/pacman -Syu --needed", output)
        self.assertIn("brightnessctl", output)
        self.assertFalse(self.config.exists())
        self.assertFalse(self.state.exists())
        self.assertFalse(self.data.exists())

    def test_conflict_backup_repeat_restore(self):
        self.create_original()
        unrelated = self.config / "foot/unrelated"
        unrelated.write_text("retain me")
        self.assertIn("Existing file needs --replace", self.invoke("install", "--skip-packages", ok=False))
        self.assertEqual(self.original.read_text(), "original\n")
        self.invoke("install", "--skip-packages", "--replace", absolute=False)
        installed = self.config / "graphite/bin/desktop"
        self.assertTrue(os.access(installed, os.X_OK))
        self.assertIn("alpha=1.0", self.original.read_text())
        installer = manage.Deployment()
        first_record = installer.current.read_bytes()
        self.assertIn("No configuration changes needed", self.invoke("install", "--skip-packages"))
        self.assertEqual(installer.current.read_bytes(), first_record)
        preview = self.invoke("uninstall", "--dry-run")
        self.assertIn(f"Restore: {self.original}", preview)
        self.assertTrue(installed.exists())
        self.invoke("uninstall")
        self.assertFalse(installed.exists())
        self.assertEqual(self.original.read_text(), "original\n")
        self.assertEqual(stat.S_IMODE(self.original.stat().st_mode), 0o640)
        self.assertEqual(unrelated.read_text(), "retain me")
        self.assertIn("No configuration changes needed", self.invoke("uninstall"))
        self.assertEqual(installer.state.stat().st_mode & 0o077, 0)

    def test_relative_xdg_uses_default_and_absolute_symlink_root(self):
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": "relative-config", "XDG_STATE_HOME": "relative-state"}):
            self.invoke("install", "--skip-packages")
            self.assertTrue((self.home / ".config/hypr/hyprland.lua").is_file())
            self.assertFalse((self.root / "relative-config").exists())
            result = subprocess.run(["python3", str(manage.REPO / "manage.py"), "restore"], cwd=self.root,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((self.home / ".config/hypr/hyprland.lua").exists())
        actual = self.root / "linked destination"
        actual.mkdir()
        self.config.symlink_to(actual, target_is_directory=True)
        self.invoke("install", "--skip-packages")
        self.assertTrue((actual / "hypr/hyprland.lua").is_file())

    def test_leaf_symlink_restored_without_touching_target(self):
        self.original.parent.mkdir(parents=True)
        target = self.root / "unmanaged"
        target.write_text("separate")
        self.original.symlink_to("../../unmanaged")
        self.invoke("install", "--skip-packages", "--replace")
        self.assertFalse(self.original.is_symlink())
        self.invoke("uninstall")
        self.assertEqual(os.readlink(self.original), "../../unmanaged")
        self.assertEqual(target.read_text(), "separate")

    def test_symlink_parent_and_directory_collision_are_rejected(self):
        other = self.root / "outside config"
        other.mkdir()
        self.config.mkdir()
        (self.config / "foot").symlink_to(other, target_is_directory=True)
        self.assertIn("Expected a real directory", self.invoke("install", "--skip-packages", "--replace", ok=False))
        self.assertFalse(any(other.iterdir()))
        (self.config / "foot").unlink()
        self.original.mkdir(parents=True)
        self.assertIn("Expected a regular file or symlink",
                      self.invoke("install", "--skip-packages", "--replace", ok=False))

    def test_local_edit_blocks_install_and_uninstall(self):
        self.invoke("install", "--skip-packages")
        self.original.write_text("local modifications")
        other = self.config / "hypr/hyprland.lua"
        self.assertIn("Locally modified", self.invoke("install", "--skip-packages", "--replace", ok=False))
        self.assertIn("Locally modified", self.invoke("uninstall", ok=False))
        self.assertEqual(self.original.read_text(), "local modifications")
        self.assertTrue(other.exists())

    def test_transaction_rolls_back_a_write_failure(self):
        self.create_original()
        installer = manage.Deployment()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            plan = installer.plan(manage.payload(), replace=True)
            actual = installer.apply

            def fail_one_write(path, before, value):
                if path == self.original and value is not None and value.get("mode") == 0o644:
                    raise OSError("injected write failure")
                actual(path, before, value)

            with patch.object(installer, "apply", side_effect=fail_one_write):
                with self.assertRaisesRegex(OSError, "injected write failure"):
                    installer.transact(plan)
        self.assertFalse(installer.pending.exists())
        self.assertFalse(installer.current.exists())
        self.assertEqual(self.original.read_text(), "original\n")
        self.assertFalse((self.config / "hypr/hyprland.lua").exists())

    def test_interrupted_transaction_is_recovered(self):
        self.create_original()
        installer = manage.Deployment()
        with contextlib.redirect_stdout(io.StringIO()):
            plan = installer.plan(manage.payload(), replace=True)
            # BaseException models interruption before the normal exception handler.
            write = manage.write_json

            def interrupt_commit(path, value):
                if path == installer.current:
                    raise SystemExit(17)
                write(path, value)

            with patch.object(manage, "write_json", side_effect=interrupt_commit):
                with self.assertRaises(SystemExit):
                    installer.transact(plan)
        self.assertTrue(installer.pending.exists())
        self.assertIn("unfinished configuration", self.invoke("install", "--skip-packages", "--replace"))
        self.invoke("uninstall")
        self.assertEqual(self.original.read_text(), "original\n")

    def test_parallel_installs_share_one_baseline(self):
        self.create_original()
        command = [str(manage.REPO / "install.sh"), "--skip-packages", "--replace"]
        processes = [subprocess.Popen(command, cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                     for _ in range(2)]
        for process in processes:
            output, _ = process.communicate(timeout=10)
            self.assertEqual(process.returncode, 0, output.decode())
        self.invoke("uninstall")
        self.assertEqual(self.original.read_text(), "original\n")

    def test_restore_after_managed_update(self):
        self.create_original()
        self.invoke("install", "--skip-packages", "--replace")
        installer = manage.Deployment()
        desired = manage.payload()
        name = "foot/foot.ini"
        updated = b"# updated release\n"
        desired[name] = (manage.signature(updated, 0o644), updated)
        with contextlib.redirect_stdout(io.StringIO()):
            plan = installer.plan(desired, replace=False)
            installer.transact(plan)
        self.assertEqual(self.original.read_bytes(), updated)
        self.invoke("uninstall")
        self.assertEqual(self.original.read_text(), "original\n")

    def test_v1_upgrade_restores_kitty_and_backs_up_xdg_data(self):
        installer = manage.Deployment()
        kitty = self.config / "kitty/kitty.conf"
        kitty.parent.mkdir(parents=True)
        kitty.write_text("original Kitty\n")
        legacy = b"legacy Graphite Kitty\n"
        service = self.data / "dbus-1/services/org.freedesktop.FileManager1.service"
        service.parent.mkdir(parents=True)
        service.write_text("original service\n")
        service.chmod(0o640)
        generic = self.config / "mimeapps.list"
        generic.write_text("[Default Applications]\ninode/directory=other.desktop;\n")
        with contextlib.redirect_stdout(io.StringIO()):
            installer.transact(installer.plan(
                {"kitty/kitty.conf": (manage.signature(legacy, 0o644), legacy)}, replace=True))
        self.assertEqual(installer.installed()["version"], 1)
        self.invoke("install", "--skip-packages", "--replace")
        self.assertEqual(kitty.read_text(), "original Kitty\n")
        self.assertIn("SystemdService=thunar.service", service.read_text())
        self.assertIn("other.desktop", generic.read_text())
        self.assertIn("No configuration changes needed", self.invoke("install", "--skip-packages"))
        with patch.dict(os.environ, {"XDG_DATA_HOME": str(self.root / "wrong data")}):
            self.assertIn("Use the installation's XDG_DATA_HOME", self.invoke("uninstall", ok=False))
        self.invoke("uninstall")
        self.assertEqual(service.read_text(), "original service\n")
        self.assertEqual(stat.S_IMODE(service.stat().st_mode), 0o640)
        self.assertFalse((self.config / "hyprland-mimeapps.list").exists())
        self.assertEqual(installer.installed()["version"], 1)

    def test_uninstall_handles_removed_managed_directory(self):
        self.invoke("install", "--skip-packages")
        self.original.unlink()
        self.original.parent.rmdir()
        self.invoke("uninstall")
        self.assertFalse(self.original.parent.exists())
        self.assertEqual(manage.Deployment().installed()["files"], {})

    def test_corrupt_original_backup_blocks_uninstall_before_writes(self):
        self.create_original()
        self.invoke("install", "--skip-packages", "--replace")
        installer = manage.Deployment()
        name = installer.installed()["files"]["foot/foot.ini"]["original"]["backup"]
        (installer.state / name).write_text("damaged")
        self.assertIn("Backup missing or failed its checksum", self.invoke("uninstall", ok=False))
        for name in manage.payload():
            self.assertTrue(installer.destination(name).exists(), name)
        self.assertFalse(installer.pending.exists())

    def test_restore_preserves_extended_attributes(self):
        self.create_original()
        os.setxattr(self.original, "user.release-test", b"original attribute")
        self.invoke("install", "--skip-packages", "--replace")
        self.assertNotIn("user.release-test", os.listxattr(self.original))
        self.invoke("uninstall")
        self.assertEqual(os.getxattr(self.original, "user.release-test"), b"original attribute")

    def test_recovery_continues_past_concurrent_edit(self):
        self.create_original()
        installer = manage.Deployment()
        with contextlib.redirect_stdout(io.StringIO()):
            plan = installer.plan(manage.payload(), replace=True)
            write = manage.write_json

            def interrupt_commit(path, value):
                if path == installer.current:
                    raise SystemExit(17)
                write(path, value)

            with patch.object(manage, "write_json", side_effect=interrupt_commit):
                with self.assertRaises(SystemExit):
                    installer.transact(plan)

        conflict = self.config / "waybar/style.css"
        conflict.write_text("concurrent change")
        with self.assertRaisesRegex(ValueError, "destination changed independently"):
            installer.recover()
        self.assertEqual(self.original.read_text(), "original\n")
        self.assertEqual(conflict.read_text(), "concurrent change")
        self.assertTrue(installer.pending.exists())
        conflict.unlink()
        installer.recover()
        self.assertFalse(installer.pending.exists())

    def test_directory_swap_during_write_cannot_redirect_target(self):
        self.config.mkdir()
        destination = self.config / "foot"
        destination.mkdir()
        moved = self.config / "moved"
        other = self.root / "unrelated"
        other.mkdir()
        (other / self.original.name).write_text("outside target")
        installer = manage.Deployment()
        backup_data = installer.backup_data

        def swap_parent(value):
            destination.rename(moved)
            destination.symlink_to(other, target_is_directory=True)
            return backup_data(value)

        data = b"new"
        value = manage.signature(data, 0o644)
        backup = installer.state / "test-file"
        manage.write_file(backup, data)
        value["backup"] = "test-file"
        with patch.object(installer, "backup_data", side_effect=swap_parent):
            with self.assertRaisesRegex(ValueError, "Directory changed"):
                installer.apply(self.original, None, value)
        self.assertEqual((other / self.original.name).read_text(), "outside target")
        self.assertEqual(list(moved.iterdir()), [])

    def test_recovery_keeps_independent_deletion_of_replaced_file(self):
        self.create_original()
        installer = manage.Deployment()
        with contextlib.redirect_stdout(io.StringIO()):
            plan = installer.plan(manage.payload(), replace=True)

            def interrupt_commit(path, value):
                if path == installer.current:
                    raise SystemExit(17)
                write(path, value)

            write = manage.write_json
            with patch.object(manage, "write_json", side_effect=interrupt_commit):
                with self.assertRaises(SystemExit):
                    installer.transact(plan)
            self.original.unlink()
            with self.assertRaisesRegex(ValueError, "destination changed independently"):
                installer.recover()
        self.assertFalse(self.original.exists())
        self.assertTrue(installer.pending.exists())

    def test_failed_dependency_transaction_never_replaces_configs(self):
        self.create_original()
        command = [str(manage.REPO / "install.sh"), "--replace"]
        with contextlib.redirect_stdout(io.StringIO()):
            with patch.object(os, "access", return_value=True), \
                 patch.object(subprocess, "run", side_effect=subprocess.CalledProcessError(1, "pacman")), \
                 patch("sys.argv", [*command[:1], "install", "--replace"]):
                with self.assertRaises(subprocess.CalledProcessError):
                    manage.main()
        self.assertEqual(self.original.read_text(), "original\n")
        self.assertFalse(manage.Deployment().current.exists())
