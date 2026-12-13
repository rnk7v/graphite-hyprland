# Installation and recovery

Graphite installs a desktop configuration, not a complete Arch operating system or a disk image. Use an up-to-date Arch Linux installation, a working graphics driver, networking, and a regular user account. Graphite targets Hyprland's 0.57 Lua configuration API.

## Fresh laptop

```sh
sudo pacman -Syu --needed git python
git clone https://github.com/rnk7v/graphite-hyprland.git
cd graphite-hyprland
./install.sh --dry-run --with laptop --with network --with power --with bluetooth --with keyring --with apps
./install.sh --with laptop --with network --with power --with bluetooth --with keyring --with apps
```

Run `start-hyprland` from a TTY, or select Hyprland in your login manager. Run the installer as your desktop user; it invokes sudo only for package installation.

The core desktop is installed with no optional flags. The optional groups are listed in [optional.tsv](../packages/optional.tsv). Combine groups by repeating `--with`:

- `laptop`, `power`: brightness controls and power profiles.
- `network`, `bluetooth`: Wi-Fi controls and Bluetooth tooling.
- `keyring`: GNOME Keyring.
- `apps`: Firefox, Micro, Mousepad, imv and supplemental fonts.
- `visualizers`: optional CAVA and CMatrix.
- `translate`, `keyboard`, `uwsm`: optional translation, on-screen keyboard and session management.

The package groups install dependencies; they do not automatically enable all system services. Configure NetworkManager, Bluetooth, your login manager and graphics drivers for your machine separately. See [hardware notes](../packages/hardware.md).

Graphite requests Bibata Modern Classic at 20 px; the cursor artwork is not bundled. See [optional system setup](system-setup.md) for cursor installation, console startup, keyring unlocking, GRUB and compressed swap.

## Existing desktop or upgrade

Run from a TTY or a different desktop session, not the Hyprland session whose files you are replacing. Review the preview:

```sh
./install.sh --dry-run --replace
./install.sh --replace
```

Add the desired optional groups to both commands. `--replace` backs up pre-existing managed paths. It does not silently discard locally edited managed files on a subsequent upgrade; save those edits separately and consult [troubleshooting](troubleshooting.md).

To manage configuration only, install the packages shown in the preview yourself and use `./install.sh --skip-packages`. Do not combine that flag with optional package groups.

Graphite preserves the original files from the first installation. To return from v2 to v1, run the v2 uninstaller before checking out and installing v1. To return to an earlier v2 revision, check out that revision and rerun the installer after reviewing its preview.

## Verify

After starting the desktop:

```sh
hyprctl configerrors
systemctl --failed
systemctl --user --failed
free -h
```

See [verification](verification.md) for the automated checks and graphical acceptance procedure.

## Restore

Use the same HOME, XDG_CONFIG_HOME, XDG_DATA_HOME and XDG_STATE_HOME as at installation.

```sh
./uninstall.sh --dry-run
./uninstall.sh
```

Uninstall removes Graphite-created managed files and restores originals, including file modes, access ACLs, user extended attributes and symlink targets. Packages, local overrides, backups and session data remain. Start a new session afterward.

The installer prints its private backup/state directory. Preserve it if you need rollback. An interrupted transaction is recovered on the next operation; see [troubleshooting](troubleshooting.md).

## Personal migration

Copy personal files, shell settings and local overrides separately after reviewing them for credentials. Wi-Fi credentials, game launchers, personal wallpaper, SSH keys, browser data and machine-specific overrides are deliberately excluded. Graphite retains its portable session lifecycle and fallback shell rather than distributing the reference laptop's entire home directory.
