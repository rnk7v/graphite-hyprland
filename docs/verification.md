# Verification

## Validation status

The published rc.1 passed 39 native Arch automated tests. The portable snapshot combines the later refinements, the tested-on-reference-laptop Wi-Fi interaction and toggle-style status bar. The [December 13, 2026 Arch container workflow](https://github.com/rnk7v/graphite-hyprland/actions/runs/49126304128) passed all 42 automated tests, 172 binding checks and the static/isolated suite on implementation commit `d17c2ac`. Full graphical acceptance on a fresh machine is still pending. The reference laptop's idle memory and service checks are not a substitute for hardware validation.

Run `./tests/check.sh` as a regular user on Arch with the core packages, `git`, `lua`, and `shellcheck` installed. It uses a disposable XDG tree and supplies test processes in place of capture, display, and power commands.

| Check | Scope |
| --- | --- |
| Configuration | Native Hyprland Lua, Foot, Fuzzel, and Waybar JSON and GTK CSS checks, plus Bash, Zsh, and Python syntax |
| Installer and recovery | Dry run, first install, repeat install, v1 upgrade, retirement of managed Kitty configuration, XDG data restoration, conflicts, concurrent installation, and interrupted transactions |
| Desktop logic | Waybar toggle and out-of-order requests, Waybar recovery, managed session startup and rejected logout, clipboard privacy and failed restore, capture and recording, Wi-Fi selection, lock-before-suspend, and wallpaper persistence |
| Publication | Exact committed paths match `publication.txt`. Review the candidate diff and staged blobs for private data before pushing. |

## Graphical acceptance

Use a disposable Arch VM with graphics and audio, or spare hardware. Keep the guest base disk and its data separate from the candidate. For a local candidate, copy only a Git bundle created from the candidate branch into the guest.

```sh
# From a checkout of main:
git bundle create graphite-candidate.bundle main
# In the disposable guest:
git clone -b main /path/to/graphite-candidate.bundle graphite-hyprland
cd graphite-hyprland
git rev-parse HEAD
./install.sh --dry-run --with apps
./install.sh --with apps
./tests/check.sh
start-hyprland
```

1. Run `hyprctl configerrors` and open a terminal and Thunar. Check opaque surfaces, square corners, instant transitions, 1 px borders, zero inner and outer gaps on regular workspaces. Check Foot's paste, Ctrl+A and alternate full-scrollback keys, and Ctrl+Enter in the fallback shell. If installed, open both optional visualizers, close them and confirm the original shell remains available. Check display-specific margins and CMatrix resizing. Then launch an app from Fuzzel, and test the file manager through both a directory and a FileManager1 request.
2. Press **Super+J** to show and hide Waybar. Restart Waybar through **Super+Ctrl+R** and check visibility is preserved. Terminate only the session's recorded Waybar process and use the shortcut to verify recovery. Open the Wi-Fi menu, move the pointer in and out, select a network, toggle the menu with a second icon click, and check that clicking outside dismisses it.
3. Send a Mako notification and check one Mako and one Hyprpolkitagent process. Log out from the session menu. Check the Graphite user units stop, then start a second native session and check they return.
4. Copy two test strings and restore the first with **Super+V**. Save a screenshot, capture a frozen region, OCR test text, record to a file, and check selected wallpaper persistence. Verify screen sharing with a portal client.
5. Press **Super+L** and confirm the black screen, hidden cursor and absence of input widgets. Verify empty Enter and an incorrect password do not unlock, then verify the correct password restores the session. Check idle behavior, Keep Awake, and suspend and resume wherever the guest or test hardware supports them. Check target-specific drivers, brightness, profiles, and Wi-Fi on disposable hardware with those features.
6. Exercise replacement and upgrade against the last stable release. Use matching config, data, and state paths throughout.

   ```sh
   git worktree add --detach ../graphite-before v1.1.1
   fixture=$(mktemp -d)
   export XDG_CONFIG_HOME="$fixture/test config" XDG_STATE_HOME="$fixture/test state"
   export XDG_DATA_HOME="$fixture/test data"
   mkdir -p "$XDG_CONFIG_HOME/kitty"
   printf 'font_size 13\n' > "$XDG_CONFIG_HOME/kitty/kitty.conf"
   chmod 640 "$XDG_CONFIG_HOME/kitty/kitty.conf"
   ../graphite-before/install.sh --skip-packages --replace
   ./install.sh --skip-packages
   ./install.sh --skip-packages
   grep -Fx 'font_size 13' "$XDG_CONFIG_HOME/kitty/kitty.conf"
   test "$(stat -c %a "$XDG_CONFIG_HOME/kitty/kitty.conf")" = 640
   ./uninstall.sh --dry-run
   ./uninstall.sh
   test ! -e "$XDG_CONFIG_HOME/hypr/hyprland.lua"
   test ! -e "$XDG_DATA_HOME/dbus-1/services/org.freedesktop.FileManager1.service"
   ```
