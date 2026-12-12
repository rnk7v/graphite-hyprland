# Graphite Hyprland

A standalone Arch Linux desktop with an opaque graphite palette, square windows, and a Waybar panel that opens with **Super+J**. Hyprland uses 2px inner gaps, zero outer gaps on regular workspaces, and 1px borders. Animations, blur, and shadows are disabled.

Press **Super+A** for Fuzzel, **Super+Enter** for Kitty, **Super+G** for quick settings, and **Super+/** for searchable shortcuts. In Kitty, **Ctrl+A** copies scrollback. Graphite includes clipboard history, screenshots, recording, offline OCR, media controls, Mako notifications, and a Hyprlock session.

## Install

Use an up-to-date Arch Linux system with a working graphics driver and a regular user account. Graphite targets Hyprland 0.57 Lua. The installer runs the Arch package transaction through sudo and manages configuration as your user.

```sh
sudo pacman -Syu --needed git python
git clone https://github.com/rnk7v/graphite-hyprland.git
cd graphite-hyprland
./install.sh --dry-run
./install.sh
```

Add `--with laptop` for brightness keys, `--with network` for NetworkManager Wi-Fi controls, or `--with apps` for a browser, file manager, and editors. You can repeat `--with` to combine groups. Review the [core packages](packages/core.tsv), [optional groups](packages/optional.tsv), and [hardware notes](packages/hardware.md). If you handle packages yourself, run the package command shown by the preview as an administrator, then run `./install.sh --skip-packages`.

On a desktop with pre-existing configuration, run from a TTY or a different session. Preview with `./install.sh --dry-run --replace`, then use `./install.sh --replace` to back up and replace the listed files. To upgrade a Graphite installation, check out the desired release and rerun the installer from a TTY. Graphite preserves the originals from your first installation and reports locally edited managed files. The same procedure from the previous release restores that release's configuration. Use `--skip-packages` for a configuration-only upgrade or rollback when its dependencies are already installed.

Start `start-hyprland` from a TTY or select **Hyprland** in your login manager. Network, login manager, drivers, and system-service configuration are administered separately.

## Restore

Use the same `HOME`, `XDG_CONFIG_HOME`, and `XDG_STATE_HOME` as at installation.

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
- [Licenses and upstream attribution](docs/attribution.md)
- [Publication allowlist](publication.txt)
