# Troubleshooting

| Symptom | Check |
| --- | --- |
| Installer finds an existing file | Review `./install.sh --dry-run --replace` and use `--replace` only for the listed paths. Directory and ownership conflicts require manual review. |
| Installer finds a locally edited managed file | Save or move the edited file aside, then retry. Restore recovers the original and an install recreates the managed copy. |
| Installer was interrupted | Run the same operation again with the same XDG paths. Its journal rolls back partial file changes before proceeding. If recovery reports a concurrent edit, save the edit separately and consult `pending.json` in the printed installer state directory. Restore the affected path to its before or after state from the journal and retry. For a damaged original backup, restore the backup from your own copy before uninstalling. |
| Installer fails before writing configuration | Verify `/etc/os-release`, Python, pacman, and administrator access. For manual package management, use the previewed package command and then `--skip-packages`. |
| Hyprland reports a Lua error | Use `hyprctl configerrors` or `Hyprland --verify-config`. Temporarily move your local override aside to isolate the error. |
| No apps, bar, or notifications after launch | Try Super+A and Super+J. An existing notification daemon or independent autostart may own the same service. Inspect the relevant session log. |
| Mako or authentication agent fails | Check `systemctl --user status graphite-session.target graphite-session-watch.service mako.service hyprpolkitagent.service` and the user journal. After correcting a unit failure, restart the affected unit from Hyprland. |
| Waybar lacks Wi-Fi, battery, or brightness | Modules depend on the detected interfaces and hardware. Brightness shortcuts need `--with laptop` and a writable backlight. |
| Nearby Wi-Fi networks are missing | Choose **Refresh nearby networks**. Use **Saved and hidden networks** to configure hidden and enterprise profiles. |
| NetworkManager prompts never appear | Use the terminal password retry or start your NetworkManager secret agent. Graphite starts a separate systemd-managed agent for polkit authorization. |
| Terminal looks wrong | Open a fresh Foot window with Super+Enter and run `foot --check-config`. Graphite's normal, drop-down, and Wi-Fi terminals use the same config. |
| Audio or recorded audio is absent | Check `wpctl status` and `pactl get-default-sink` in the session. Recording uses the default sink's monitor through PipeWire's PulseAudio compatibility. |
| Portal screen sharing fails | Check `systemctl --user status xdg-desktop-portal-hyprland` and confirm the user session received the correct `WAYLAND_DISPLAY`. |
| Lock screen is completely black | This is intentional. Type your account password and press Enter; there is no visible feedback. If the display has powered off, wake it first. See [lock-screen customization](customization.md#lock-screen) for visible widgets. |
| Locking or suspend fails | Review `lock.log` and `idle.log` in the session runtime directory. Graphite requests suspend after Hyprland confirms the lock. |
| OCR fails or uses the wrong language | Run `tesseract --list-langs`. Check the selected region and `GRAPHITE_OCR_LANG`. |
| The bar or selected wallpaper fails to start | Inspect `waybar.log` or `wallpaper.log` in the session runtime directory below. |
| Waybar is stuck or needs to reload | Press Super+Ctrl+R to restart it. `"$GRAPHITE_DESKTOP" bar-reset` restarts it hidden. Use Super+J to toggle visibility after a restart. |

Session logs are under `$XDG_RUNTIME_DIR/graphite-$HYPRLAND_INSTANCE_SIGNATURE/`. Use the log for the failing component. For a package or hardware issue, include package versions and relevant error lines when reporting it. Review any logs for personal path and device information before sharing.

An existing Hyprland installation can keep its old includes and related files on disk. If a display manager explicitly starts a different configuration, update the invocation to use the default XDG Lua entry point. If you used a separate XDG configuration directory during installation, pass the same XDG variables into the session.
