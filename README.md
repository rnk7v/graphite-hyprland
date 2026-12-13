# Graphite Hyprland

**Portable desktop snapshot (v2.0.0-rc.2).** Incorporates the reference laptop's simplified Waybar and quick settings and the verified-on-laptop Wi-Fi popup behavior. The combined installer has not yet completed a fresh native Arch validation or graphical acceptance run. Stable v1 and the tested v2.0.0-rc.1 remain available.

A standalone Arch Linux desktop with an opaque graphite palette, square windows, Foot, and Thunar. Press **Super+J** to toggle Waybar. Hyprland uses zero inner and outer gaps on regular workspaces, and 1px borders. Animations, blur, and shadows are disabled.

Press **Super+A** for Fuzzel, **Super+Enter** for Foot, **Super+G** for quick settings, and **Super+/** for searchable shortcuts. In Foot, **Ctrl+A** or **Ctrl+Shift+Alt+C** copies scrollback. Graphite includes clipboard history, screenshots, recording, offline OCR, media controls, systemd-managed Mako notifications, and a Hyprlock session.

## Install

Use an up-to-date Arch Linux system with a working graphics driver and a regular user account. Graphite targets Hyprland 0.57 Lua. The installer runs the Arch package transaction through sudo and manages configuration as your user.

```sh
sudo pacman -Syu --needed git python
git clone https://github.com/rnk7v/graphite-hyprland.git
cd graphite-hyprland
git checkout portable-final
./install.sh --dry-run --with laptop --with network --with power --with bluetooth --with keyring --with apps
./install.sh --with laptop --with network --with power --with bluetooth --with keyring --with apps
```

Add `--with laptop` for brightness keys, `--with network` for NetworkManager Wi-Fi controls, `--with apps` for a browser and editors, or `--with visualizers` for CAVA and CMatrix. You can repeat `--with` to combine groups. Review the [core packages](packages/core.tsv), [optional groups](packages/optional.tsv), and [hardware notes](packages/hardware.md). If you handle packages yourself, run the package command shown by the preview as an administrator, then run `./install.sh --skip-packages`.

On a desktop with pre-existing configuration, run from a TTY or a different session. Preview with `./install.sh --dry-run --replace`, then use `./install.sh --replace` to back up and replace the listed files. To upgrade, check out the desired release and rerun the installer from a TTY. Graphite preserves the originals from your first installation, restores the original Kitty configuration during the v1 upgrade, and reports locally edited managed files. To return to v1, run the v2 uninstaller before checking out and installing v1. Use `--skip-packages` for a configuration-only change when the target release's dependencies are installed.

Run `start-hyprland` from a TTY or select **Hyprland** in your login manager. Graphite selects Bibata Modern Classic at 20 px. Install the cursor artwork separately to use the theme. [Cursor setup and optional system tuning](docs/system-setup.md)

## New laptop notes

Graphite installs the desktop, not a full disk image. Install Arch and the appropriate graphics driver first; enable and configure NetworkManager (and Bluetooth if needed) separately. Set your desired login shell, install the Bibata cursor artwork if desired, and migrate personal files and credentials separately. See [optional system setup](docs/system-setup.md) for TTY startup, keyring, and zram. The installer does not install Plasma, Quickshell, or ydotool and does not remove existing packages or disable unrelated services. The reference laptop reported about 1.0 GiB used at idle after cleanup; this is a machine-specific observation, not a hardware-independent guarantee. Personal shell configuration, game launchers, local overrides, Wi-Fi credentials and other private files are not bundled. The portable installer retains its own managed session lifecycle and fallback shell rather than copying the live home directory wholesale.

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
