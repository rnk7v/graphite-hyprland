#!/usr/bin/env bash
# SPDX-License-Identifier: CC0-1.0
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."
root=$PWD
mkdir -p .test
scope=$(mktemp -d -- "$root/.test/check.XXXXXX")
trap 'rm -rf -- "$scope"' EXIT
mkdir -p "$scope"/{home,runtime,state,cache,data}
chmod 700 "$scope/runtime"
export HOME="$scope/home" XDG_RUNTIME_DIR="$scope/runtime"
export XDG_STATE_HOME="$scope/state" XDG_CACHE_HOME="$scope/cache" XDG_DATA_HOME="$scope/data"
export XDG_CONFIG_HOME="$scope/config with spaces and 'quotes'"
unset WAYLAND_DISPLAY DISPLAY WAYLAND_SOCKET HYPRLAND_INSTANCE_SIGNATURE
export DBUS_SESSION_BUS_ADDRESS="unix:path=$scope/runtime/no-session-bus"
export DBUS_SYSTEM_BUS_ADDRESS="unix:path=$scope/runtime/no-system-bus"
export PYTHONDONTWRITEBYTECODE=1
export PATH=/usr/bin:/bin

if command -v git >/dev/null && [[ $(git rev-parse --show-toplevel 2>/dev/null) == "$root" ]]; then
    tracked=$(git ls-files | LC_ALL=C sort)
    if [[ $tracked != "$(LC_ALL=C sort publication.txt)" ]]; then
        printf '%s\n' 'Tracked files differ from publication.txt.' >&2
        exit 1
    fi
fi

for file in install.sh uninstall.sh config/graphite/bin/{capture,desktop,session-lib}; do
    bash -n "$file"
done
shellcheck -x -s bash install.sh uninstall.sh config/graphite/bin/{capture,desktop,session-lib}
zsh -n config/graphite/zsh/.zshrc
python3 - <<'PYTHON'
from pathlib import Path

path = Path("config/graphite/bin/wifi")
compile(path.read_bytes(), str(path), "exec")
PYTHON
python3 -m unittest discover -s tests -v

./install.sh --skip-packages
for file in "$XDG_CONFIG_HOME"/hypr/hyprland.lua "$XDG_CONFIG_HOME"/hypr/graphite/*.lua; do
    luac -p "$file"
done
lua tests/config.lua "$XDG_CONFIG_HOME"
python3 -m json.tool "$XDG_CONFIG_HOME/waybar/config.jsonc" >/dev/null
python3 - "$XDG_CONFIG_HOME/waybar/style.css" <<'PYTHON'
import ctypes
import os
import sys

gtk = ctypes.CDLL("libgtk-3.so.0")
gtk.gtk_css_provider_new.restype = ctypes.c_void_p
gtk.gtk_css_provider_load_from_path.argtypes = (
    ctypes.c_void_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_void_p),
)
error = ctypes.c_void_p()
if not gtk.gtk_css_provider_load_from_path(
    gtk.gtk_css_provider_new(), os.fsencode(sys.argv[1]), ctypes.byref(error)
):
    raise SystemExit("GTK rejected the Waybar stylesheet")
PYTHON

desktop=$XDG_CONFIG_HOME/graphite/bin/desktop
printf 'isolated clipboard sample' |
    XDG_CONFIG_HOME=relative-config XDG_CACHE_HOME=relative-cache "$desktop" clipboard-store
printf 'sensitive clipboard sample' | CLIPBOARD_STATE=sensitive "$desktop" clipboard-store
db=$XDG_DATA_HOME/graphite-desktop/clipboard.db
entries=$(cliphist -config-path /dev/null -db-path "$db" list)
[[ $entries == *'isolated clipboard sample' && $entries != *'sensitive clipboard sample'* ]]
[[ $(stat -c %a "$db") == 600 ]]

fuzzel --config "$XDG_CONFIG_HOME/fuzzel/fuzzel.ini" --check-config
python3 - "$XDG_CONFIG_HOME/fuzzel/fuzzel.ini" "$XDG_CONFIG_HOME/mako/config" <<'PYTHON'
from configparser import ConfigParser
from pathlib import Path
import sys

fuzzel = ConfigParser(interpolation=None)
fuzzel.read(sys.argv[1])
assert all(len(color) == 8 and color.endswith("ff") for color in fuzzel["colors"].values())
assert fuzzel["border"]["radius"] == "0" and fuzzel["border"]["width"] == "1"
mako = Path(sys.argv[2]).read_text().splitlines()
assert all(line.endswith("ff") for line in mako if "-color=#" in line)
assert "border-radius=0" in mako and "border-size=1" in mako
PYTHON
kitty +runpy 'from kitty.config import load_config
import sys
errors = []
options = load_config(sys.argv[1], accumulate_bad_lines=errors)
print(*errors, sep="\n")
assert not errors
assert options.background_opacity == 1
assert not options.dynamic_background_opacity
assert not options.transparent_background_colors' "$XDG_CONFIG_HOME/kitty/kitty.conf"
grep -Fxq 'map ctrl+a launch --type=background --stdin-source=@screen_scrollback /usr/bin/wl-copy' \
    "$XDG_CONFIG_HOME/kitty/kitty.conf"
Hyprland --verify-config -c "$XDG_CONFIG_HOME/hypr/hyprland.lua"
./uninstall.sh
printf '%s\n' 'Static and isolated checks passed.'
