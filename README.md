# Graphite Hyprland

A minimal, standalone Hyprland desktop for Arch Linux. Opaque graphite surfaces, instant transitions, keyboard-first controls, and a small set of carefully chosen applications.

[![Checks](https://github.com/rnk7v/graphite-hyprland/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/rnk7v/graphite-hyprland/actions/workflows/checks.yml)

**Current version:** 2.0.0-rc.3 · **Platform:** Arch Linux / Hyprland 0.57 Lua

## Features

- Square, opaque windows, 1 px borders, zero regular-workspace gaps, no animations, blur, or shadows.
- Foot terminal, Thunar file manager, Fuzzel launcher, and a toggleable Waybar.
- Compact quick settings, Wi-Fi controls with outside-click dismissal, Mako notifications, and media controls.
- Clipboard history, screenshots, region recording, offline OCR, and a distraction-free black lock screen.
- A reversible installer, explicit package manifests, and local overrides for different hardware.

The reference laptop reports approximately **1.0 GiB idle RAM**, zero swap use, and no configuration errors or failed services after its system cleanup. Memory use varies by hardware, installed applications, and session services.

## Installation

Start with an up-to-date Arch Linux installation, a regular user account, and working graphics and networking. Run the following from a TTY or a different desktop session:

```sh
sudo pacman -Syu --needed git python
git clone https://github.com/rnk7v/graphite-hyprland.git
cd graphite-hyprland
./install.sh --with laptop --with network --with power --with bluetooth --with keyring --with apps
```

Start the desktop with `start-hyprland`, or choose Hyprland in your login manager. The optional groups above are a convenient laptop setup; omit groups you do not need. Run `./install.sh --dry-run` with the same options to preview the transaction.

For existing configurations, hardware setup, or a configuration-only installation, see the [installation guide](docs/install.md). Graphite does not remove unrelated packages, change your bootloader, or migrate personal credentials.

## Controls

| Shortcut | Action |
| --- | --- |
| Super + Enter | Terminal |
| Super + A | Application launcher |
| Super + J | Toggle status bar |
| Super + G | Quick settings |
| Super + E | File manager |
| Super + V | Clipboard history |
| Super + L | Lock (black screen; type password and press Enter) |
| Super + / | Search all shortcuts |

See the [complete shortcut reference](docs/shortcuts.md).

## Uninstall

```sh
./uninstall.sh --dry-run
./uninstall.sh
```

The installer restores managed originals and leaves unrelated files and installed packages alone. See [installation and recovery](docs/install.md) for details.

## Documentation

- [Installation and recovery](docs/install.md)
- [Customization](docs/customization.md)
- [Keyboard shortcuts](docs/shortcuts.md)
- [Optional system setup](docs/system-setup.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Verification](docs/verification.md)
- [Changelog](CHANGELOG.md)

## Status and licensing

The default branch contains the current portable v2 snapshot. The [Arch automated suite](https://github.com/rnk7v/graphite-hyprland/actions/runs/49126304128) passed all 42 tests, 172 binding checks and static configuration checks on December 13, 2026, for the previous snapshot. The rc.3 lock-screen change has been exercised on the reference laptop; its automated checks and fresh-machine graphical acceptance are not yet verified. Full graphical acceptance on a fresh machine remains unverified; the [v1.1.1 release](https://github.com/rnk7v/graphite-hyprland/releases/tag/v1.1.1) remains the previous stable release.

Graphite includes adaptations of end-4 and contributors' dots-hyprland. See [licenses](LICENSE.md) and [attribution](docs/attribution.md) for file-level licensing and upstream sources.
