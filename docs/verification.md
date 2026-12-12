# Verification

Development checks ran with Arch's Hyprland 0.57.2, Waybar 0.16.0, Fuzzel 1.15.0, Kitty 0.51.1, Mako 1.11.0, Hypridle 0.1.8, and Hyprlock 0.9.8. The active desktop's Lua include graph was read and evaluated against an instrumented Hyprland API that recorded settings and shortcuts without launching any commands.

| Check | Result |
| --- | --- |
| Appearance | Both graphs resolved to disabled animations, blur, and shadows, 0px rounding, 2px inner gaps, 0px regular outer gaps, and 1px borders. Border and solid-background colors match. The reference's 15px scratchpad inset and 90% window opacity are retained. |
| Bindings | The reference registers 183 shortcuts. Graphite registers 174, after dropping four private tool bindings, one AI selection binding, three test notifications, and the non-consuming Alt+F4 reminder. The original shutdown chord now confirms. |
| Syntax | ShellCheck, Bash, Zsh, Python, Lua, Waybar JSON and GTK CSS, Fuzzel's checker, and Kitty's parser passed. Hyprland reported `config ok` on the isolated installation. Hypridle parsed the three timeout rules and Hyprlock reached Wayland connection without reporting a parse error. |
| Installer | Eleven tests passed for preview, collision refusal, allowlisted install, repeat install, absolute and relative paths, symlinks, mode preservation, edits, restoration, failed package transaction, injected write failure, interruption recovery, and concurrent installation. |
| Desktop helpers | Six mocked workflow tests passed for screenshot paths, frozen region capture, canceled OCR, translation consent, shutdown confirmation, wallpaper persistence, and recording finalization. |
| Packages | Package names were checked against Arch sync metadata. Installed executable owners and missing optional executable providers were checked separately. |
| Privacy | The publication allowlist was checked against the Git tree and its text scanned for credentials, private paths and identifiers, keys, database or archive files, and generated or copied private state. |
| Live desktop | A private virtual session could not start because the sandbox refused a private Unix socket bind. Live rendering, key delivery, lock authentication, suspend, portal sharing, and first-boot hardware behavior remain unverified. |

Run the repeatable checks on Arch as a regular user. They use a temporary XDG tree and skip package installation.

```sh
./tests/check.sh
```

The test runner needs the project's core packages plus `lua` and `shellcheck`. Arch's Hyprland config verifier may print an IPC socket diagnostic in restricted environments. Its parser result is printed separately.

## Differences from the reference

The desktop starts with a solid graphite background. Waybar starts on the first show request and uses the same toggle chord. The Zsh fallback is scoped to Graphite's terminal shortcuts. Kitty's custom search kitten and remote-control rules are replaced by built-in scrollback search. The system cursor theme follows the user's setup until a cursor theme is selected locally. Graphite uses generic app launchers, derives monitor settings from the actual outputs, and enables Wayland portals and its Polkit agent for ordinary desktop use. It applies 90% opacity to ordinary windows and full opacity to fullscreen windows. Browser-specific opacity can be added locally.

Optional groups cover laptop brightness, power profiles, networking tools, Bluetooth, the on-screen keyboard, translation, everyday apps, UWSM, and XWayland. Graphite's runtime starts clipboard watchers, Mako, Hypridle, and the Polkit agent, with Waybar and the wallpaper daemon launched as needed. Keyring startup, audio effects, shell-specific state, personal automation, and game or VPN integrations are outside the default session.
