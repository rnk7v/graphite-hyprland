# Verification

## Release candidate status

The uploaded Ultra implementation reported 39 passing static/isolated tests before its last two edits. A subsequent independent Debian run passed 21 desktop-logic tests unchanged and 18 installer tests in a separate fixture with the Arch/pacman platform guard simulated. The production guard is unchanged. Bash, Python and Waybar JSON syntax and the publication allowlist were also checked. The rc.1 publication subsequently passed all 39 native Arch automated tests and configuration checks. The follow-up development branch changes have not yet passed a fresh native Arch run; run the suite before tagging another candidate. The disposable VM booted during development, but full graphical acceptance was interrupted and is not claimed. This candidate is not a stable release.

Run `./tests/check.sh` as a regular user on Arch with the core packages, `git`, `lua`, and `shellcheck` installed. It uses a disposable XDG tree and supplies test processes in place of capture, display, and power commands.

| Check | Scope |
| --- | --- |
| Configuration | Native Hyprland Lua, Foot, Fuzzel, and Waybar JSON and GTK CSS checks, plus Bash, Zsh, and Python syntax |
| Installer and recovery | Dry run, first install, repeat install, v1 upgrade, retirement of managed Kitty configuration, XDG data restoration, conflicts, concurrent installation, and interrupted transactions |
| Desktop logic | Dual-Super and out-of-order Waybar requests, Waybar recovery, managed session startup and rejected logout, clipboard privacy and failed restore, capture and recording, Wi-Fi selection, lock-before-suspend, and wallpaper persistence |
| Publication | Exact committed paths match `publication.txt`. Review the candidate diff and staged blobs for private data before pushing. |

## Graphical acceptance

Use a disposable Arch VM with graphics and audio, or spare hardware. Keep the guest base disk and its data separate from the candidate. For a local candidate, copy only a Git bundle created from the candidate branch into the guest.

```sh
git bundle create graphite-candidate.bundle graphite-v2.0.0-candidate
# In the disposable guest:
git clone -b graphite-v2.0.0-candidate /path/to/graphite-candidate.bundle graphite-hyprland
cd graphite-hyprland
git rev-parse HEAD
./install.sh --dry-run --with apps
./install.sh --with apps
./tests/check.sh
start-hyprland
```

1. Run `hyprctl configerrors` and open a terminal and Thunar. Check opaque surfaces, square corners, instant transitions, 1 px borders, zero inner and outer gaps on regular workspaces. Check Foot's paste, Ctrl+A and alternate full-scrollback keys, and Ctrl+Enter in the fallback shell. If installed, open both optional visualizers, close them and confirm the original shell remains available. Check display-specific margins and CMatrix resizing. Then launch an app from Fuzzel, and test the file manager through both a directory and a FileManager1 request.
2. Exercise **Super+J** with either Super key and both release orders. Check **Super+Shift+J** pin and unpin, and release Super+J while pinned. Restart Waybar through **Super+Ctrl+R** and confirm a pinned bar is restored and a hidden bar stays hidden. Terminate only the session's recorded Waybar process and use the shortcut to verify recovery. Check the panel menus where the VM exposes supported devices.
3. Send a Mako notification and check one Mako and one Hyprpolkitagent process. Log out from the session menu. Check the Graphite user units stop, then start a second native session and check they return.
4. Copy two test strings and restore the first with **Super+V**. Save a screenshot, capture a frozen region, OCR test text, record to a file, and check selected wallpaper persistence. Verify screen sharing with a portal client.
5. Verify lock and unlock, idle behavior, and suspend and resume wherever the guest or test hardware supports them. Check target-specific drivers, brightness, profiles, and Wi-Fi on disposable hardware with those features.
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
