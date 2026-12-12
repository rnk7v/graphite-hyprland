# Changelog

## v2.0.0-rc.1

- Replace Kitty with opaque Foot terminals for regular windows, the drop-down, and Wi-Fi authentication. Move full scrollback copying to Ctrl+Shift+Alt+C.
- Make Thunar the default file manager in Hyprland and provide FileManager1 activation, a GTK file chooser, and a working Micro launcher.
- Start Waybar hidden. Support asynchronous hold-to-peek and pin, both Super keys, sequenced visibility requests, and restart on the next request after a crash.
- Tie Mako and Hyprpolkitagent to the native Hyprland session through systemd. Preserve the optional UWSM entry point.
- Apply the 20 px Bibata cursor setting and compact Zsh defaults. Keep 750 clipboard entries.
- Extend installer recovery to managed XDG data files. Restore the original Kitty file on upgrade, and document opt-in console startup, keyring, GRUB, and zram setup.

## v1.1.1

- Harden capture, clipboard restore, and Wi-Fi failure paths.
