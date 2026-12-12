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

If you install the Bibata Modern Classic Xcursor theme separately, use `hl.env("XCURSOR_THEME", "Bibata-Modern-Classic")` and `hyprctl setcursor Bibata-Modern-Classic 24`. Set `HYPRCURSOR_THEME` only if you also install a compatible Hyprcursor theme. [Bibata upstream](https://github.com/ful1e5/Bibata_Cursor)

## App configuration and data

Kitty uses your existing Zsh startup files when present. Otherwise, the terminal shortcuts use the supplied Zsh prompt, completion, shortcuts, and history settings. Your login shell is unchanged. Kitty's Ctrl+F uses its built-in scrollback search. Graphite's terminal shortcuts share an opaque Kitty process per Hyprland session. After modifying Kitty's startup opacity settings, open a fresh Kitty process to verify the new settings.

Mako, Waybar, Hypridle, Hyprlock, Fuzzel, and Kitty each have a standard XDG configuration file. The installer checks managed files for edits before replacing or restoring them. Keep a copy of any edits or carry them in your own checkout. For Hyprland-specific settings use `local.lua` so upgrades can apply directly.

The Wi-Fi control uses NetworkManager and opens from Waybar or **Super+O**. It shows the current connection first, lists nearby networks from NetworkManager's cache, and offers a manual refresh. If a protected network needs credentials and no desktop secret agent is available, retry with the terminal password prompt. **Saved and hidden networks** opens NetworkManager's full editor.

Screenshots and recordings go into `Screenshots` and `Recordings` under your XDG Pictures and Videos folders. Clipboard entries are stored locally in `${XDG_DATA_HOME:-$HOME/.local/share}/graphite-desktop/clipboard.db`. Clipboard managers may retain sensitive copied content. The following command opens a confirmation before clearing Graphite's history.

```sh
"${XDG_CONFIG_HOME:-$HOME/.config}/graphite/bin/desktop" clipboard-wipe
```

Suspend defaults to 15 minutes of inactivity, after locking at five minutes and turning displays off at ten. **Toggle keep awake** in quick settings applies an idle inhibitor for the session. The suspend shortcut waits for Hyprland to confirm the lock before asking systemd to sleep.
