#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import uuid


REPO = Path(__file__).resolve().parent


def rows(name):
    for line in (REPO / "packages" / name).read_text().splitlines():
        line = line.partition("#")[0].split()
        if line:
            yield line


def xdg(name, default):
    value = Path(os.environ.get(name, ""))
    return (value if value.is_absolute() else Path.home() / default).resolve()


def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write_file(path, data, mode=0o600):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".graphite-")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            os.fchmod(handle.fileno(), mode)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(name, path)
        sync_dir(path.parent)
    finally:
        Path(name).unlink(missing_ok=True)


def write_json(path, value):
    write_file(path, (json.dumps(value, indent=2) + "\n").encode())


def signature(data, mode):
    return {"type": "file", "mode": mode, "sha256": hashlib.sha256(data).hexdigest()}


def inspect(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if info.st_uid != os.getuid():
        raise ValueError(f"File belongs to another user: {path}")
    if stat.S_ISLNK(info.st_mode):
        return {"type": "link", "target": os.readlink(path)}
    if stat.S_ISREG(info.st_mode):
        if info.st_mode & (stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX):
            raise ValueError(f"Special permission bits on {path}")
        return signature(path.read_bytes(), stat.S_IMODE(info.st_mode))
    raise ValueError(f"Expected a regular file or symlink: {path}")


def relative(name):
    path = Path(name)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError(f"Invalid manifest path: {name}")
    return path


class Deployment:
    def __init__(self):
        self.config = xdg("XDG_CONFIG_HOME", ".config")
        key = hashlib.sha256(os.fsencode(self.config)).hexdigest()[:16]
        self.state = xdg("XDG_STATE_HOME", ".local/state") / "graphite-installer" / key
        self.current = self.state / "installed.json"
        self.pending = self.state / "pending.json"

    def destination(self, name):
        path = self.config
        parts = relative(name).parts
        for part in parts[:-1]:
            path /= part
            if path.is_symlink() or (path.exists() and not path.is_dir()):
                raise ValueError(f"Expected a real directory: {path}")
        target = path / parts[-1]
        if target.is_relative_to(REPO / "config") or target.is_relative_to(self.state):
            raise ValueError(f"Destination overlaps the project or its backups: {target}")
        return target

    def installed(self):
        if not self.current.exists():
            return {"transaction": None, "files": {}}
        data = json.loads(self.current.read_text())
        if data.get("version") != 1 or data.get("config") != str(self.config):
            raise ValueError(f"Unexpected installation metadata: {self.current}")
        return data

    def apply(self, path, value):
        if value is None:
            path.unlink(missing_ok=True)
            if path.parent.exists():
                sync_dir(path.parent)
        elif value["type"] == "file":
            data = (self.state / relative(value["backup"])).read_bytes()
            if signature(data, value["mode"])["sha256"] != value["sha256"]:
                raise ValueError(f"Backup failed its checksum: {value['backup']}")
            write_file(path, data, value["mode"])
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=path.parent, prefix=".graphite-") as temp:
                link = Path(temp) / "link"
                link.symlink_to(value["target"])
                os.replace(link, path)
                sync_dir(path.parent)

    def recover(self):
        if not self.pending.exists():
            return
        journal = json.loads(self.pending.read_text())
        if self.installed()["transaction"] != journal["transaction"]:
            print("Rolling back unfinished configuration changes.", file=sys.stderr)
            conflicts = []
            for name in reversed(journal["applied"]):
                change = journal["changes"][name]
                path = self.destination(name)
                actual = inspect(path)
                before = change["before"]
                if actual == without_backup(before):
                    continue
                if actual != without_backup(change["after"]):
                    conflicts.append(str(path))
                    continue
                self.apply(path, before)
            if conflicts:
                raise ValueError(f"Recovery found concurrent edits in {', '.join(conflicts)}. See {self.pending}")
        self.pending.unlink()
        sync_dir(self.state)

    def plan(self, payload, replace):
        existing = self.installed()["files"]
        plan = {}
        conflicts = []
        for name in sorted(existing.keys() | payload.keys()):
            path = self.destination(name)
            before = inspect(path)
            old = existing.get(name)
            source = payload.get(name)
            if old and before is not None and before != old["installed"]:
                conflicts.append(f"Locally modified managed file: {path}")
            elif old is None and before is not None and not replace:
                conflicts.append(f"Existing file needs --replace: {path}")
            original = old["original"] if old else before
            after = source[0] if source else original
            if before != without_backup(after) or (source is not None and old is None) or source is None:
                verb = "Install" if source and before is None else "Replace" if source else "Remove" if after is None else "Restore"
                print(f"{verb}: {path}")
                plan[name] = (before, old, source)
        if conflicts:
            raise ValueError("\n".join(conflicts))
        return plan

    def transact(self, plan):
        transaction = uuid.uuid4().hex
        snapshot = self.state / "backups" / transaction
        snapshot.mkdir(parents=True, mode=0o700)
        sync_dir(snapshot.parent)
        sync_dir(self.state)
        files = self.installed()["files"]
        changes = {}
        for name, (before, old, source) in plan.items():
            path = self.destination(name)
            if before and before["type"] == "file":
                data = path.read_bytes()
                if signature(data, before["mode"]) != before:
                    raise ValueError(f"File changed during backup: {path}")
                backup = snapshot / "before" / relative(name)
                write_file(backup, data)
                before = dict(before, backup=str(backup.relative_to(self.state)))

            original = old["original"] if old else before
            if source:
                desired, data = source
                staged = snapshot / "after" / relative(name)
                write_file(staged, data)
                after = dict(desired, backup=str(staged.relative_to(self.state)))
                files[name] = {"original": original, "installed": desired}
            else:
                after = original
                files.pop(name)

            changes[name] = {"before": before, "after": after}

        journal = {"transaction": transaction, "changes": changes, "applied": []}
        write_json(self.pending, journal)
        try:
            for name, change in changes.items():
                path = self.destination(name)
                if inspect(path) != without_backup(change["before"]):
                    raise ValueError(f"File changed during installation: {path}")
                journal["applied"].append(name)
                write_json(self.pending, journal)
                self.apply(path, change["after"])
            write_json(self.current, {
                "version": 1, "transaction": transaction, "config": str(self.config), "files": files,
            })
        except (Exception, KeyboardInterrupt):
            self.recover()
            raise
        self.pending.unlink()
        sync_dir(self.state)
        print(f"Backup files: {snapshot}")


def without_backup(value):
    if value is None:
        return None
    return {key: item for key, item in value.items() if key != "backup"}


def payload():
    files = {}
    for mode, name in rows("files.tsv"):
        path = REPO / "config" / relative(name)
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in project payload: {path}")
        data = path.read_bytes()
        files[name] = (signature(data, int(mode, 8)), data)
    return files


def package_command(groups):
    names = [row[0] for row in rows("core.tsv")]
    names.extend(package for group, package, *_ in rows("optional.tsv") if group in groups)
    return ["pacman", "-Syu", "--needed", *dict.fromkeys(names)]


def platform_checks():
    release = Path("/etc/os-release").read_text()
    if not re.search(r"^ID=(?:arch|\"arch\"|'arch')$", release, re.MULTILINE):
        raise ValueError("This installer requires Arch Linux.")
    if os.geteuid() == 0:
        raise ValueError("Run the installer as your desktop user.")
    if not shutil.which("pacman"):
        raise ValueError("pacman is required.")


def check_hyprland():
    if not shutil.which("Hyprland"):
        raise ValueError("Hyprland is missing after package installation.")
    version_info = subprocess.check_output(["Hyprland", "--version-json"], text=True)
    version = json.loads(version_info)["tag"]
    match = re.match(r"v?(\d+)\.(\d+)", version)
    if not match or tuple(map(int, match.groups())) < (0, 57):
        raise ValueError(f"Hyprland 0.57 or newer is required. Found {version}.")
    with tempfile.TemporaryDirectory(prefix="graphite-verify-") as runtime:
        env = {**os.environ, "XDG_CONFIG_HOME": str(REPO / "config"), "XDG_RUNTIME_DIR": runtime}
        env.pop("HYPRLAND_INSTANCE_SIGNATURE", None)
        subprocess.run(["Hyprland", "--verify-config", "-c", str(REPO / "config/hypr/hyprland.lua")],
                       check=True, env=env)


def main():
    parser = argparse.ArgumentParser(description="Install or restore the Graphite Hyprland configuration.")
    subparsers = parser.add_subparsers(dest="action", required=True)
    groups = sorted({row[0] for row in rows("optional.tsv")})
    install = subparsers.add_parser("install")
    install.add_argument("--replace", action="store_true", help="back up pre-existing files on the managed paths")
    install.add_argument("--skip-packages", action="store_true", help="manage configuration only")
    install.add_argument("--with", dest="groups", metavar="GROUP", choices=groups, action="append", default=[])
    for subparser in (install, subparsers.add_parser("uninstall", aliases=["restore"])):
        subparser.add_argument("--dry-run", action="store_true", help="show changes without writing anything")
    args = parser.parse_args()

    platform_checks()
    os.umask(0o077)
    deployment = Deployment()
    installing = args.action == "install"
    desired = payload() if installing else {}
    packages = package_command(args.groups) if installing and not args.skip_packages else None
    if installing and args.skip_packages and args.groups:
        parser.error("--with requires package installation")
    replace = installing and args.replace
    print(f"Configuration: {deployment.config}")
    print(f"Installer state: {deployment.state}")
    if packages:
        print("Package transaction: " + shlex.join(["sudo", *packages]), flush=True)
    if args.dry_run:
        if deployment.pending.exists():
            raise ValueError("An interrupted operation needs recovery. Run again without --dry-run.")
        if not deployment.plan(desired, replace):
            print("No configuration changes needed.")
        return
    if not installing and not deployment.state.exists():
        print("No installation found.")
        return

    deployment.state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if deployment.state.is_symlink() or deployment.state.stat().st_uid != os.getuid():
        raise ValueError(f"Invalid installer state directory: {deployment.state}")
    if deployment.state.stat().st_mode & 0o077:
        raise ValueError(f"Installer state must be private: {deployment.state}")
    fd = os.open(deployment.state, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        deployment.recover()
        plan = deployment.plan(desired, replace)
        if packages:
            if not shutil.which("sudo"):
                raise ValueError("sudo is unavailable. Run the printed pacman command as root, then use --skip-packages.")
            subprocess.run(["sudo", *packages], check=True)
            check_hyprland()
        if plan:
            deployment.transact(plan)
        else:
            print("No configuration changes needed.")
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(f"Graphite: {error}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("Graphite: interrupted.", file=sys.stderr)
        sys.exit(130)
