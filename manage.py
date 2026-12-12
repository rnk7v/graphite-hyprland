#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
import argparse
import base64
from contextlib import contextmanager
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
DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
PACMAN = "/usr/bin/pacman"
SUDO = "/usr/bin/sudo"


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


def preserve_attr(name):
    return name == "system.posix_acl_access" or name.startswith("user.")


def identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def read_entry(path, directory=None):
    """Read an owned regular file or a symlink without following the final component."""
    try:
        info = os.stat(path, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return None, None
    if info.st_uid != os.getuid():
        raise ValueError(f"File belongs to another user: {path}")
    if stat.S_ISLNK(info.st_mode):
        return {"type": "link", "target": os.readlink(path, dir_fd=directory)}, None
    if not stat.S_ISREG(info.st_mode):
        raise ValueError(f"Expected a regular file or symlink: {path}")
    if info.st_mode & (stat.S_ISUID | stat.S_ISGID | stat.S_ISVTX):
        raise ValueError(f"Special permission bits on {path}")
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW, dir_fd=directory)
    with os.fdopen(fd, "rb") as handle:
        if identity(os.fstat(fd)) != identity(info):
            raise ValueError(f"File changed while opening it: {path}")
        data = handle.read()
        attrs = {name: base64.b64encode(os.getxattr(fd, name)).decode()
                 for name in os.listxattr(fd) if preserve_attr(name)}
        if identity(os.fstat(fd)) != identity(info):
            raise ValueError(f"File changed while reading it: {path}")
    entry = signature(data, stat.S_IMODE(info.st_mode))
    if attrs:
        entry["attrs"] = attrs
    return entry, data


def read_json(path):
    entry, data = read_entry(path)
    if entry is None:
        return None
    if data is None:
        raise ValueError(f"Expected regular installer metadata: {path}")
    result = json.loads(data)
    if not isinstance(result, dict):
        raise ValueError(f"Invalid installer metadata: {path}")
    return result


@contextmanager
def open_parent(path, create=False):
    # Pin the parent so a symlink swap cannot redirect the final write.
    fd = os.open(path.anchor, DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            try:
                child = os.open(part, DIRECTORY, dir_fd=fd)
            except FileNotFoundError:
                if not create:
                    raise
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                    os.fsync(fd)
                except FileExistsError:
                    pass
                child = os.open(part, DIRECTORY, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def relative(name):
    path = Path(name)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError(f"Invalid manifest path: {name}")
    return path


def payload_path(name):
    if name.startswith("@data/"):
        return "data", relative(name.removeprefix("@data/"))
    return "config", relative(name)


class Deployment:
    def __init__(self):
        self.config = xdg("XDG_CONFIG_HOME", ".config")
        self.data = xdg("XDG_DATA_HOME", ".local/share")
        key = hashlib.sha256(os.fsencode(self.config)).hexdigest()[:16]
        self.state = xdg("XDG_STATE_HOME", ".local/state") / "graphite-installer" / key
        self.current = self.state / "installed.json"
        self.pending = self.state / "pending.json"

    def destination(self, name):
        scope, leaf = payload_path(name)
        path = self.data if scope == "data" else self.config
        parts = leaf.parts
        for part in parts[:-1]:
            path /= part
            if path.is_symlink() or (path.exists() and not path.is_dir()):
                raise ValueError(f"Expected a real directory: {path}")
        target = path / parts[-1]
        if any(target.is_relative_to(root) for root in (REPO / "config", REPO / "data", self.state)):
            raise ValueError(f"Destination overlaps the project or its backups: {target}")
        return target

    def installed(self):
        data = read_json(self.current)
        if data is None:
            return {"transaction": None, "files": {}}
        if data.get("version") not in (1, 2) or data.get("config") != str(self.config):
            raise ValueError(f"Unexpected installation metadata: {self.current}")
        self.check_data_root(data)
        return data

    def check_data_root(self, metadata):
        if "data" in metadata and metadata["data"] != str(self.data):
            raise ValueError(f"Use the installation's XDG_DATA_HOME: {metadata['data']}")

    def backup_data(self, value):
        backup = self.state / relative(value["backup"])
        try:
            with open_parent(backup) as fd:
                _, data = read_entry(backup.name, fd)
        except FileNotFoundError:
            data = None
        if data is None or signature(data, value["mode"])["sha256"] != value["sha256"]:
            raise ValueError(f"Backup missing or failed its checksum: {backup}")
        return data

    def apply(self, path, before, after):
        expected = without_backup(before)
        if before is None and after is None:
            return
        with open_parent(path, create=after is not None) as fd:
            if read_entry(path.name, fd)[0] != expected:
                raise ValueError(f"File changed during installation: {path}")
            if after is None:
                if expected is not None:
                    os.unlink(path.name, dir_fd=fd)
                    os.fsync(fd)
                return

            name = ".graphite-" + uuid.uuid4().hex
            try:
                if after["type"] == "file":
                    data = self.backup_data(after)
                    stage = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=fd)
                    with os.fdopen(stage, "wb") as handle:
                        handle.write(data)
                        os.fchmod(handle.fileno(), after["mode"])
                        attrs = after.get("attrs", {})
                        for attr in os.listxattr(stage):
                            if preserve_attr(attr) and attr not in attrs:
                                os.removexattr(stage, attr)
                        for attr, data in attrs.items():
                            if not preserve_attr(attr):
                                raise ValueError(f"Unexpected file attribute: {attr}")
                            os.setxattr(stage, attr, base64.b64decode(data, validate=True))
                        handle.flush()
                        os.fsync(handle.fileno())
                elif after["type"] == "link":
                    os.symlink(after["target"], name, dir_fd=fd)
                else:
                    raise ValueError(f"Unexpected backup type for {path}")

                cached = os.fstat(fd)
                current = path.parent.stat(follow_symlinks=False)
                if (cached.st_dev, cached.st_ino) != (current.st_dev, current.st_ino):
                    raise ValueError(f"Directory changed during installation: {path.parent}")
                if expected is None:
                    os.link(name, path.name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
                else:
                    if read_entry(path.name, fd)[0] != expected:
                        raise ValueError(f"File changed during installation: {path}")
                    os.replace(name, path.name, src_dir_fd=fd, dst_dir_fd=fd)
                os.fsync(fd)
            finally:
                try:
                    os.unlink(name, dir_fd=fd)
                except FileNotFoundError:
                    pass

    def recover(self):
        journal = read_json(self.pending)
        if journal is None:
            return
        self.check_data_root(journal)
        if self.installed()["transaction"] != journal["transaction"]:
            print("Rolling back unfinished configuration changes.", file=sys.stderr)
            conflicts = []
            for name in reversed(journal["applied"]):
                try:
                    change = journal["changes"][name]
                    path = self.destination(name)
                    actual = read_entry(path)[0]
                    before = change["before"]
                    if actual == without_backup(before):
                        continue
                    if actual != without_backup(change["after"]):
                        raise ValueError("destination changed independently")
                    self.apply(path, actual, before)
                except (OSError, ValueError) as error:
                    conflicts.append(f"{name}: {error}")
            if conflicts:
                raise ValueError(f"Recovery needs attention. See {self.pending}\n" + "\n".join(conflicts))
        self.pending.unlink()
        sync_dir(self.state)

    def plan(self, payload, replace):
        existing = self.installed()["files"]
        plan = {}
        conflicts = []
        for name in sorted(existing.keys() | payload.keys()):
            path = self.destination(name)
            before = read_entry(path)[0]
            old = existing.get(name)
            source = payload.get(name)
            if old and before is not None and before != old["installed"]:
                conflicts.append(f"Locally modified managed file: {path}")
            elif old is None and before is not None and not replace:
                conflicts.append(f"Existing file needs --replace: {path}")
            original = old["original"] if old else before
            after = source[0] if source else original
            if original and original["type"] == "file" and old:
                self.backup_data(original)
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
                with open_parent(path) as parent:
                    observed, data = read_entry(path.name, parent)
                if observed != before:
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
        if any(name.startswith("@data/") for name in changes):
            journal["data"] = str(self.data)
        write_json(self.pending, journal)
        try:
            for name, change in changes.items():
                path = self.destination(name)
                journal["applied"].append(name)
                write_json(self.pending, journal)
                self.apply(path, change["before"], change["after"])
            metadata = {
                "version": 1, "transaction": transaction, "config": str(self.config), "files": files,
            }
            if any(name.startswith("@data/") for name in files):
                metadata.update(version=2, data=str(self.data))
            write_json(self.current, metadata)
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
        scope, leaf = payload_path(name)
        path = REPO / scope / leaf
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in project payload: {path}")
        data = path.read_bytes()
        files[name] = (signature(data, int(mode, 8)), data)
    return files


def package_command(groups):
    names = [row[0] for row in rows("core.tsv")]
    names.extend(package for group, package, *_ in rows("optional.tsv") if group in groups)
    return [PACMAN, "-Syu", "--needed", "--", *dict.fromkeys(names)]


def platform_checks():
    release = Path("/etc/os-release").read_text()
    if not re.search(r"^ID=(?:arch|\"arch\"|'arch')$", release, re.MULTILINE):
        raise ValueError("This installer requires Arch Linux.")
    if os.geteuid() == 0:
        raise ValueError("Run the installer as your desktop user.")
    if not os.access(PACMAN, os.X_OK):
        raise ValueError("pacman is required.")


def check_hyprland():
    if not shutil.which("Hyprland"):
        raise ValueError("Hyprland is missing after package installation.")
    version_info = subprocess.check_output(["Hyprland", "--version-json"], text=True)
    version = json.loads(version_info)["version"]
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
        subparser.add_argument("--version", action="version", version=(REPO / "VERSION").read_text().strip())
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
    print(f"User data: {deployment.data}")
    print(f"Installer state: {deployment.state}")
    if packages:
        print("Package transaction: " + shlex.join([SUDO, *packages]), flush=True)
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
    fd = os.open(deployment.state, DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        deployment.recover()
        plan = deployment.plan(desired, replace)
        if packages:
            if not os.access(SUDO, os.X_OK):
                raise ValueError("sudo is unavailable. Run the printed pacman command as root, then use --skip-packages.")
            subprocess.run([SUDO, *packages], check=True)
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
