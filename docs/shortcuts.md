# Keyboard shortcuts

**Super+/** opens the searchable list of described Hyprland bindings. **Super** is usually the Windows or Command key.

## Windows and workspaces

| Shortcut | Action |
| --- | --- |
| Super+Q | Close the active window |
| Super+Shift+Alt+Q | Enter Hyprland's click-to-kill mode |
| Super+Tab | Cycle windows |
| Super+arrows, Super+[ or Super+] | Focus in a direction |
| Super+Shift+arrows | Move the active window |
| Super+left or middle mouse drag / Super+right mouse drag | Move / resize |
| Super+; / Super+' | Shrink / grow the split ratio |
| Super+Alt+Space | Float or tile the active window |
| Super+D / Super+F / Super+Alt+F | Maximize / fullscreen / signal fullscreen to the client |
| Super+P | Pin a floating window |
| Ctrl+Super+Backslash | Resize to 640 × 480 |
| Super+1–0 | Focus a slot in the current group of ten workspaces |
| Super+Alt+1–0 | Send a window to a slot without following it |
| Super+Page Up/Down or Ctrl+Super+Left/Right | Previous / next relative workspace on this monitor |
| Ctrl+Super+Page Up/Down | Alternate relative workspace binding |
| Super+wheel / Ctrl+Super+wheel | Step across workspaces / step across workspaces on this monitor |
| Ctrl+Super+Alt+Left/Right | Previous / next occupied workspace on this monitor |
| Ctrl+Super+[ or ] / Ctrl+Super+Up or Down | Step by one global workspace / five relative workspaces |
| Super+Shift+Page Up/Down, Super+Alt+Page Up/Down, or Ctrl+Super+Shift+Left/Right | Move the active window to an adjacent relative workspace |
| Super+Shift+wheel or Super+Alt+wheel | Move the active window to an adjacent relative workspace |
| Super+S, Ctrl+Super+S, or Super+mouse button 275 | Toggle the scratchpad |
| Super+Alt+S | Send the active window to the scratchpad |
| Super+- / Super+= | Zoom out / in. Keypad minus and plus also work. |
| Super+Alt+F1 | Toggle the virtual-machine submap. Press again to return. |

The number row, raw number-row keycodes, and keypad are available for workspace focus. Move-to-slot also supports the keypad. Workspace `0` selects the tenth slot. On touchpads, three-finger swipe moves a window, three-finger pinch toggles fullscreen, and four-finger horizontal swipe changes workspace. Four-finger up or down opens quick settings.

## Launcher and session

| Shortcut | Action |
| --- | --- |
| Super+A | Fuzzel application launcher |
| Hold Super+J | Peek at Waybar until J or the last held Super key is released |
| Super+Shift+J | Pin or unpin Waybar |
| Super+G or Super+Alt+A | Quick settings |
| Super+N | Notification history, dismissal, and Do Not Disturb |
| Super+M / Ctrl+Super+V | Media menu / audio mixer |
| Super+B / Super+O | Bluetooth / NetworkManager text UI when available |
| Super+I / Super+K | System settings / optional on-screen keyboard |
| Super+L / Super+Shift+L | Lock / suspend |
| Ctrl+Alt+Delete | Lock, suspend, log out, reboot, or shut down |
| Ctrl+Super+Shift+Alt+Delete | Confirm shutdown |
| Ctrl+Super+R / Ctrl+Super+Alt+R | Reload desktop widgets / reload Hyprland |
| Ctrl+Super+Alt+/ | Open your local Lua override file |
| Super+Enter, Super+T, or Ctrl+Alt+T | Foot terminal |
| Super+Z | Open or close the drop-down terminal |
| Super+E / Super+W | File manager / browser |
| Super+C / Super+X | Code editor / text editor |
| Ctrl+Shift+Escape | Processes in Foot |
| Ctrl+Super+Shift+Alt+W | Office suite, if installed |

Foot and Thunar are core packages. The `apps` group adds Firefox, Micro, Mousepad, imv, and supplemental fonts. Bindings for other applications use an installed command if available and can be customized locally.

## Capture, clipboard, and wallpaper

| Shortcut | Action |
| --- | --- |
| Super+V / Super+. | Clipboard history / emoji picker |
| Super+Shift+C | Copy a color to the clipboard |
| Print / Ctrl+Print | Copy active monitor screenshot / save and copy it |
| Super+Shift+S | Freeze the screen and copy a selected region |
| Super+Shift+X | Copy OCR text from a region |
| Super+Shift+T | Send OCR text for online translation after confirmation |
| Super+Shift+A | Save and copy a region, then open Google Lens for manual upload |
| Super+Shift+R or Super+Alt+R | Start or stop region recording |
| Ctrl+Alt+R | Start or stop active-monitor recording |
| Super+Shift+Alt+R | Start or stop active-monitor recording with system audio |
| Ctrl+Super+T / Ctrl+Super+Alt+T | Choose / randomize the static wallpaper |

## Audio, brightness, and media

| Shortcut | Action |
| --- | --- |
| Audio raise/lower keys | Change output volume by 2%, capped at 150% |
| Audio mute or Super+Shift+M | Toggle output mute |
| Mic mute, Alt+Audio Mute, or Super+Alt+M | Toggle microphone mute |
| Play/Pause or Super+Shift+P | Play or pause |
| Next or Super+Shift+N / Previous or Super+Shift+B | Next / previous track |
| Super+Shift+Alt+mouse button 276 / 275 | Next / previous track |
| Brightness raise/lower keys | Change display backlight by 5% |
| Super+F10 / F11 / F12 | Power saver / balanced / performance when supported |

## Terminal shortcuts

| Shortcut | Action |
| --- | --- |
| Ctrl+A or Ctrl+Shift+Alt+C | Copy the available terminal scrollback to the clipboard |
| Ctrl+Shift+C | Copy the current selection |
| Ctrl+C | Interrupt the foreground command |
| Ctrl+V or Ctrl+Shift+V | Paste from the clipboard |
| Ctrl+F or Ctrl+Shift+R | Search terminal scrollback |

In Foot, use Home to move to the beginning of the line. The Graphite fallback Zsh accepts Ctrl+Enter as Enter and ignores unused Ctrl+semicolon, Ctrl+apostrophe, Ctrl+period and Ctrl+comma sequences. Existing user Zsh configurations are not overwritten. Optional `cava` and `cm` launch fullscreen visualizers from the fallback shell and return to that shell when closed. Clipboard history stores up to 750 text and image entries, subject to cliphist's per-entry size limit.
