#!/usr/bin/env bash
# SPDX-License-Identifier: CC0-1.0
set -eu
if ! command -v python3 >/dev/null; then
    printf '%s\n' 'Python 3 is required. On Arch, install it with sudo pacman -Syu --needed python.' >&2
    exit 1
fi
exec python3 "$(dirname -- "${BASH_SOURCE[0]}")/manage.py" install "$@"
