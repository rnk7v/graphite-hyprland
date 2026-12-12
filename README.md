# Graphite Hyprland

A standalone Arch Linux desktop with square windows, a graphite palette, and a bar that stays out of the way until you press **Super+J**. Hyprland uses 2px inner gaps, zero outer gaps on regular workspaces, and 1px borders. Compositor animations, blur, shadows, and rounding are disabled.

Press **Super+A** for Fuzzel, **Super+Enter** for Kitty, **Super+G** for quick settings, and **Super+/** for the live shortcut list. The session includes clipboard history, color and emoji pickers, screenshots, recording, offline OCR, audio and media keys, and the Mako notification and Hyprlock idle/lock workflow.

## Install

Use an up-to-date Arch Linux installation with a working [graphics driver](packages/hardware.md), Git, Python, and an ordinary user account with `sudo` access for pacman. The configuration targets Hyprland 0.57 Lua and was checked with 0.57.2. If Git or Python is missing, install those prerequisites as an administrator.

```sh
sudo pacman -Syu --needed git python
```

From the cloned checkout, preview the exact packages and configuration paths, then install as your desktop user.

```sh
./install.sh --dry-run
./install.sh
```

For a laptop with a backlight and a set of general-purpose apps, use `./install.sh --with laptop --with apps`. Optional groups can be combined and previewed. See the [core manifest](packages/core.tsv), [optional groups](packages/optional.tsv), and [hardware notes](packages/hardware.md). The installer uses a full pacman upgrade to avoid a partial Arch upgrade. If you manage the package transaction yourself, use the printed pacman command as an administrator and then run `./install.sh --skip-packages`.

For an existing setup, preview replacements from a TTY or another desktop session. With `--replace`, the installer backs up each conflicting file on the [managed paths](packages/files.tsv). It checks for locally edited managed files on later runs. Upgrades use the same installer and preserve the first installation's originals.

```sh
./install.sh --dry-run --replace
./install.sh --replace
```

Start `start-hyprland` from a TTY, or select **Hyprland** in your existing login manager. The installer leaves session changes to you. It needs elevated privileges only for the pacman transaction and writes configuration as your user. It leaves boot, network, VPN, login-manager, and system-service settings to the system owner.

## Restore or uninstall

Run with the same `HOME`, `XDG_CONFIG_HOME`, and `XDG_STATE_HOME` used at installation.

```sh
./uninstall.sh --dry-run
./uninstall.sh
# Equivalent explicit restoration command
python3 manage.py restore
```

This removes files created by Graphite and restores the prior files, modes, and symlink targets. Packages, private backups under `${XDG_STATE_HOME:-$HOME/.local/state}/graphite-installer`, personal overrides, and session data stay in place. A new login uses the restored configuration.

## Reference

- [Keyboard shortcuts](docs/shortcuts.md)
- [Displays, app bindings, wallpaper, and local overrides](docs/customization.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Testing and reference comparison](docs/verification.md)
- [Licenses and upstream attribution](docs/attribution.md)
- [Publication allowlist](publication.txt)
