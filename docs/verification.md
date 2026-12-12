# Verification

Run `./tests/check.sh` as a regular user on Arch with the core packages, `git`, `lua`, and `shellcheck` installed. It runs native syntax and isolated file-operation checks against a temporary XDG tree. The desktop-helper tests supply test processes in place of capture, display, and power commands.

| Check | Scope |
| --- | --- |
| Native parsers | Hyprland 0.57.2 Lua config, Fuzzel, Kitty, Waybar JSON and GTK CSS, Bash, Zsh, and Python |
| Installer | Initial and repeated installs, upgrade and restoration, paths with spaces and quotes, relative XDG fallback, symlinks, permission and attribute preservation, concurrent writes, corrupt backups, failed writes, and interrupted recovery |
| Desktop logic | Launcher and workspace bindings, screenshot paths, frozen region cleanup, consent for translation and power actions, lock-before-suspend ordering, wallpaper persistence, recorder stop, Wi-Fi selection, systemd-managed authentication startup, and native cliphist privacy behavior |
| Reference | 174 of the reference's 183 shortcut chords. Four private tool bindings, an AI selection binding, three test notifications, and an Alt+F4 reminder were omitted. Colors, opacity, border and gap values, and the 15px scratchpad inset were verified through the Lua config graph. |
| Release contents | Exact tracked tree checked against the publication allowlist, Arch package manifests, and the file-level license inventory |

The development sandbox denied Unix socket creation, blocking a nested graphical session. The native Hyprland config verifier still reports its parser result. Actual rendering, input and lock authentication, suspend and resume, and screen sharing require the following acceptance run.

## Graphical acceptance on isolated Arch

1. Use a disposable Arch VM with Wayland-capable graphics and virtual audio, or a spare device. Create a regular test user and snapshot the guest. Use a scratch VM profile and test data. To run against the unpublished commit, make a Git bundle on the development machine and copy only that bundle into the guest.

   ```sh
   git bundle create graphite-candidate.bundle main v1.0.0
   ```

2. In the guest, install the prerequisites, clone the bundle, match `git rev-parse HEAD` to the release commit, then install as the guest user. The dry run should list the intended packages and XDG destinations.

   ```sh
   sudo pacman -Syu --needed git lua python shellcheck
   git clone -b main /path/to/graphite-candidate.bundle graphite-hyprland
   cd graphite-hyprland
   git rev-parse HEAD
   ./install.sh --dry-run --with apps
   ./install.sh --with apps
   ./tests/check.sh
   start-hyprland
   ```

3. In Hyprland, check `hyprctl configerrors`, then open two windows. Confirm the graphite colors, square corners, 1px borders, narrow gaps, and immediate transitions. Check **Super+J** starts and toggles Waybar. Exercise Fuzzel, Kitty, Mako with `notify-send Graphite "Test notification"`, window focus and move, workspace focus and move, and the scratchpad. Keep a Kitty window over a visible wallpaper during sustained scrolling and partial-line updates, and check that no wallpaper shows through on any redraw. Open the Waybar Wi-Fi, Bluetooth, and sound menus over a tiled application, dismiss them, and check that the original window keeps its size and can immediately receive input. With disposable networking, exercise joining a saved network and a protected network. Add or resize a virtual display, confirm the preferred mode with `hyprctl monitors`, and test an explicit scale in `local.lua`.
4. Copy two test strings and recover the earlier one with **Super+V**. Save a screenshot, capture a frozen region, OCR visible text, and record both a region and an output with system audio. Play back the files. Select and clear a local wallpaper, then relaunch the session to check wallpaper persistence. Test application screen sharing through a portal client if installed.
5. Lock and unlock with the guest user's password. Test idle locking, display off and resume, manual suspend and resume, and session-menu cancellation and logout. For a shorter idle cycle, temporarily lower the three Hypridle timeouts inside the disposable guest, then restore the original file. Try the optional UWSM session if you intend to use it. Check brightness, power profiles, and any vendor-specific driver or suspend behavior on disposable hardware that exposes those capabilities.
6. Back at the guest TTY, verify an upgrade over the previous tree and restoration with custom XDG locations. The following creates a pre-existing Kitty file, installs from the previous commit, then upgrades using the same destinations. Both the original contents and mode should return after uninstall.

   ```sh
   git worktree add --detach ../graphite-before v1.0.0
   export XDG_CONFIG_HOME="$HOME/test config" XDG_STATE_HOME="$HOME/test state"
   mkdir -p "$XDG_CONFIG_HOME/kitty"
   printf 'font_size 13\n' > "$XDG_CONFIG_HOME/kitty/kitty.conf"
   chmod 640 "$XDG_CONFIG_HOME/kitty/kitty.conf"
   ../graphite-before/install.sh --skip-packages --replace
   ./install.sh --skip-packages
   ./install.sh --skip-packages
   ./uninstall.sh --dry-run
   ./uninstall.sh
   grep -Fx 'font_size 13' "$XDG_CONFIG_HOME/kitty/kitty.conf"
   test "$(stat -c %a "$XDG_CONFIG_HOME/kitty/kitty.conf")" = 640
   test ! -e "$XDG_CONFIG_HOME/hypr/hyprland.lua"
   ```
