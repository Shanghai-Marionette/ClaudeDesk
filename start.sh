#!/bin/sh
set -eu
cd "$(dirname "$0")"
export DISPLAY="${DISPLAY:?Run in an X11 desktop}" PYTHONPATH="$PWD/qt" LD_LIBRARY_PATH="$PWD/lib/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
exec python3 main.py "$@"
