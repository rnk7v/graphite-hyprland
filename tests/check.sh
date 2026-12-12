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
unset WAYLAND_DISPLAY DISPLAY WAYLAND_SOCKET HYPRLAND_INSTANCE_SIGNATURE DBUS_SESSION_BUS_ADDRESS
export PYTHONDONTWRITEBYTECODE=1
export PATH=/usr/bin:/bin

for file in install.sh uninstall.sh config/graphite/bin/{capture,desktop,session-lib}; do
    bash -n "$file"
done
shellcheck -x -s bash install.sh uninstall.sh config/graphite/bin/{capture,desktop,session-lib}
zsh -n config/graphite/zsh/.zshrc
python3 -m unittest discover -s tests -v

./install.sh --skip-packages
for file in "$XDG_CONFIG_HOME"/hypr/hyprland.lua "$XDG_CONFIG_HOME"/hypr/graphite/*.lua; do
    luac -p "$file"
done
lua tests/config.lua "$XDG_CONFIG_HOME"
python3 -m json.tool "$XDG_CONFIG_HOME/waybar/config.jsonc" >/dev/null
fuzzel --config "$XDG_CONFIG_HOME/fuzzel/fuzzel.ini" --check-config
kitty +runpy 'from kitty.config import load_config; import sys; errors = []; load_config(sys.argv[1], accumulate_bad_lines=errors); print(*errors, sep="\n"); sys.exit(bool(errors))' "$XDG_CONFIG_HOME/kitty/kitty.conf"
Hyprland --verify-config -c "$XDG_CONFIG_HOME/hypr/hyprland.lua"
./uninstall.sh
printf '%s\n' 'Static and isolated checks passed.'
