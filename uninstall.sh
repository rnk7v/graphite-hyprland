#!/usr/bin/env bash
# SPDX-License-Identifier: CC0-1.0
set -eu
exec python3 "$(dirname -- "${BASH_SOURCE[0]}")/manage.py" uninstall "$@"
