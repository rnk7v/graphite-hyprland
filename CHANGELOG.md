# Changelog

## v2.0.0-rc.3

- Reduce Hyprlock to a pure black screen with no visible widgets, cursor or animations. Type the account password and press Enter to unlock; empty input is ignored.
- Document the invisible lock input, recovery and optional quiet GRUB startup. Keep the installer strictly per-user; do not modify PAM, filesystem checks, watchdogs or system logging automatically.
- The lock-screen design was exercised on the reference laptop. Automated checks for this revision and fresh-machine graphical acceptance remain pending.

## v2.0.0-rc.2

- Incorporate the Wi-Fi popup fixes: outside-click dismissal, toggle on second icon click, smaller popup and persistent focus behavior.
- Use a simple Super+J Waybar toggle and lightweight quick settings, matching the reference laptop's controls.
- Preserve the portable installer, session lifecycle and optional hardware setup; do not bundle personal files or automatically remove system packages.
- Remove inner gaps on regular tiled workspaces; retain 1 px borders and the special workspace inset.
- Restore Ctrl+A scrollback copying while keeping the alternate shortcut.
- Handle Ctrl+Enter and unused extended Ctrl+punctuation sequences in the fallback Zsh editor.
- Add optional fullscreen CAVA and CMatrix launchers that preserve the originating shell, with adjustable cell dimensions for different displays.
- Consolidate the portable desktop on the default branch and document fresh installation, recovery, and validation. All 42 automated tests and static configuration checks passed in the Arch CI run; full graphical acceptance remains pending.

## v2.0.0-rc.1

- Replace Kitty with opaque Foot terminals for regular windows, the drop-down, and Wi-Fi authentication. Move full scrollback copying to Ctrl+Shift+Alt+C.
- Make Thunar the default file manager in Hyprland and provide FileManager1 activation, a GTK file chooser, and a working Micro launcher.
- Start Waybar hidden. Support asynchronous hold-to-peek and pin, both Super keys, sequenced visibility requests, and restart on the next request after a crash.
- Tie Mako and Hyprpolkitagent to the native Hyprland session through systemd. Preserve the optional UWSM entry point.
- Apply the 20 px Bibata cursor setting and compact Zsh defaults. Keep 750 clipboard entries.
- Extend installer recovery to managed XDG data files. Restore the original Kitty file on upgrade, and document opt-in console startup, keyring, GRUB, and zram setup.

## v1.1.1

- Harden capture, clipboard restore, and Wi-Fi failure paths.
