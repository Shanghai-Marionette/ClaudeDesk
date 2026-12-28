#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -d "$HOME/.local/share/workbench/claude-accounts" ]; then
  export DISPLAY="${DISPLAY:-:77}"
  export LD_LIBRARY_PATH="$PWD/lib/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  set -- --disable-gpu --in-process-gpu --disable-dev-shm-usage "$@"
fi
if [ -x runtime-electron/electron ]; then
  exec ./runtime-electron/electron "$PWD/electron" "$@"
fi
cd electron
if [ ! -x node_modules/electron/dist/electron ]; then
  npm ci --no-audit --no-fund
  node -p "require('electron')"
fi
exec ./node_modules/electron/dist/electron "$PWD" "$@"
