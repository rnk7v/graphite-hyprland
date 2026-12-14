# Customize Graphite

Place compositor overrides in `${XDG_CONFIG_HOME:-$HOME/.config}/graphite/local.lua`. Hyprland loads this file last and the installer leaves it to you. For an external display, a keyboard layout, and an application binding, use the names shown by your own system.

```lua
hl.monitor({ output = "HDMI-A-1", mode = "preferred", position = "auto-right", scale = 1 })
hl.config({ input = { kb_layout = "us,gb", kb_options = "grp:win_space_toggle" } })

hl.unbind("SUPER + W")
hl.bind("SUPER + W", hl.dsp.exec_cmd("firefox"), { description = "Open Firefox" })
```

Use `hyprctl monitors all` to see available modes and `hyprctl devices` to check keyboard names. The default uses preferred modes, automatic positioning, and scale 1. You can set a fractional scale for a HiDPI panel. Keep workstation-specific window rules, game and VPN shortcuts, and developer commands in your local file. Reload with **Ctrl+Super+Alt+R**.

## Wallpaper, cursor, and OCR language

The desktop starts with a solid `#131313` background. Use **Ctrl+Super+T** to pick a local image. **Ctrl+Super+Alt+T** chooses a random image under the XDG Pictures folder's `Wallpapers` subdirectory. You can override that folder and the OCR language in `local.lua`.

```lua
hl.env("GRAPHITE_WALLPAPERS", os.getenv("HOME") .. "/Pictures/My Wallpapers")
hl.env("GRAPHITE_OCR_LANG", "eng+deu")
```

Install the corresponding Tesseract language data, such as `tesseract-data-deu`. Pick **Solid background** in quick settings to clear the saved wallpaper. The daemon starts on demand, and selection persists as an absolute path in `${XDG_STATE_HOME:-$HOME/.local/state}/graphite-desktop/wallpaper`.

Graphite requests Bibata Modern Classic at 20 px by default. Install the Xcursor artwork separately; use `hyprctl setcursor Bibata-Modern-Classic 20` to apply it in the current session. Set `HYPRCURSOR_THEME` only if you also install a compatible Hyprcursor theme. [Bibata upstream](https://github.com/ful1e5/Bibata_Cursor)

## App configuration and data

Mako, Waybar, Hypridle, Hyprlock, Fuzzel, and Foot each have a standard XDG configuration file. The installer checks managed files for edits before replacing or restoring them. Keep a copy of any edits or carry them in your own checkout. For Hyprland-specific settings use `local.lua` so upgrades can apply directly. Graphite’s Foot shortcuts use your existing Zsh startup file if present, or the Graphite fallback with history, completion and a compact Git prompt. Your login shell is unchanged. Ctrl+F searches scrollback; Ctrl+A or Ctrl+Shift+Alt+C copies the available scrollback. Home moves to the beginning of the shell line. Open a new Foot window after changing its configuration.

The Wi-Fi control uses NetworkManager and opens from Waybar or **Super+O**. The Waybar popup stays open when the pointer leaves it and closes on an outside click or a second Wi-Fi icon click. It shows the current connection first, lists nearby networks from NetworkManager's cache, and offers a manual refresh. If a protected network needs credentials and no desktop secret agent is available, retry with the terminal password prompt. **Saved and hidden networks** opens NetworkManager's full editor. An optional executable `graphite/local/session` can override the quick settings action; it is not managed by the installer.

Screenshots and recordings go into `Screenshots` and `Recordings` under your XDG Pictures and Videos folders. Clipboard entries are stored locally in `${XDG_DATA_HOME:-$HOME/.local/share}/graphite-desktop/clipboard.db`. Clipboard managers may retain sensitive copied content. The following command opens a confirmation before clearing Graphite's history.

```sh
"${XDG_CONFIG_HOME:-$HOME/.config}/graphite/bin/desktop" clipboard-wipe
```

## Lock screen

Super+L opens a pure black Hyprlock screen. There is deliberately no clock, cursor, password field or visible failure feedback. Type your account password and press Enter to unlock; an empty submission is ignored. The lock is still authenticated by Hyprlock, not a display-off shortcut. If you need visible feedback or a clearer distinction from sleep, back up `${XDG_CONFIG_HOME:-$HOME/.config}/hypr/hyprlock.conf` and add a native label and input-field using the [Hyprlock configuration reference](https://wiki.hypr.land/Hypr-Ecosystem/hyprlock/). Test lock and unlock before relying on a customized configuration.

Suspend defaults to 15 minutes of inactivity, after locking at five minutes and turning displays off at ten. **Toggle keep awake** in quick settings applies an idle inhibitor for the session. The suspend shortcut waits for Hyprland to confirm the lock before asking systemd to sleep.

## Optional visualizers and keyboard behavior

Install the `visualizers` package group for CAVA and CMatrix. The Graphite fallback Zsh supplies `cava` and `cm` fullscreen launchers when those programs are installed. Both leave the originating shell intact. CAVA uses its own configuration; no personal CAVA colors or audio configuration are bundled. The launchers remove Foot padding and default to 20px line height and 1px letter spacing, which worked on the reference 1920×1080 display. On other displays, set `GRAPHITE_VISUALIZER_LINE_HEIGHT` and `GRAPHITE_VISUALIZER_LETTER_SPACING` as needed; exact edge coverage is not guaranteed. CMatrix may need restarting after resizing. Users with their own Zsh startup file can selectively copy the functions and bindings from `config/graphite/zsh/.zshrc`. The fallback shell binds Ctrl+Enter to accept-line and ignores four otherwise unused Ctrl+punctuation sequences without changing other terminal applications.
