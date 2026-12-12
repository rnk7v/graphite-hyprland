# Graphite Hyprland

**Follow-up development branch (unreleased).** The published v2.0.0-rc.1 passed all 39 native Arch automated tests. The refinements on this branch require a new native validation run before tagging another candidate; full graphical acceptance and hardware-specific compatibility are not yet established. See [verification](docs/verification.md). The stable v1 release remains available.

A standalone Arch Linux desktop with an opaque graphite palette, square windows, Foot, and Thunar. Hold **Super+J** to peek at Waybar and press **Super+Shift+J** to pin it. Hyprland uses zero inner and outer gaps on regular workspaces, and 1px borders. Animations, blur, and shadows are disabled.

Press **Super+A** for Fuzzel, **Super+Enter** for Foot, **Super+G** for quick settings, and **Super+/** for searchable shortcuts. In Foot, **Ctrl+A** or **Ctrl+Shift+Alt+C** copies scrollback. Graphite includes clipboard history, screenshots, recording, offline OCR, media controls, systemd-managed Mako notifications, and a Hyprlock session.

## Install

Use an up-to-date Arch Linux system with a working graphics driver and a regular user account. Graphite targets Hyprland 0.57 Lua. The installer runs the Arch package transaction through sudo and manages configuration as your user.

```sh
sudo pacman -Syu --needed git python
git clone https://github.com/rnk7v/graphite-hyprland.git
cd graphite-hyprland
# Published tested candidate (the unreleased branch has additional refinements):
git checkout v2.0.0-rc.1
./install.sh --dry-run
./install.sh
```

Add `--with laptop` for brightness keys, `--with network` for NetworkManager Wi-Fi controls, `--with apps` for a browser and editors, or `--with visualizers` for CAVA and CMatrix. You can repeat `--with` to combine groups. Review the [core packages](packages/core.tsv), [optional groups](packages/optional.tsv), and [hardware notes](packages/hardware.md). If you handle packages yourself, run the package command shown by the preview as an administrator, then run `./install.sh --skip-packages`.

On a desktop with pre-existing configuration, run from a TTY or a different session. Preview with `./install.sh --dry-run --replace`, then use `./install.sh --replace` to back up and replace the listed files. To upgrade, check out the desired release and rerun the installer from a TTY. Graphite preserves the originals from your first installation, restores the original Kitty configuration during the v1 upgrade, and reports locally edited managed files. To return to v1, run the v2 uninstaller before checking out and installing v1. Use `--skip-packages` for a configuration-only change when the target release's dependencies are installed.

Run `start-hyprland` from a TTY or select **Hyprland** in your login manager. Graphite selects Bibata Modern Classic at 20 px. Install the cursor artwork separately to use the theme. [Cursor setup and optional system tuning](docs/system-setup.md)

## Restore

Use the same `HOME`, `XDG_CONFIG_HOME`, `XDG_DATA_HOME`, and `XDG_STATE_HOME` as at installation.

```sh
./uninstall.sh --dry-run
./uninstall.sh
```

Uninstall removes Graphite-created config files and restores originals, including file modes, access ACLs, user extended attributes, and symlink targets. Packages, backed-up files, local overrides, and session data stay in place. Start a new session to use the restored configuration.

## Reference

- [Keyboard shortcuts](docs/shortcuts.md)
- [Displays, wallpaper, apps, and local overrides](docs/customization.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Verification and graphical acceptance](docs/verification.md)
- [Changelog](CHANGELOG.md)
- [Licenses and upstream attribution](docs/attribution.md)
- [Publication allowlist](publication.txt)
