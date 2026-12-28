#!/bin/sh
set -eu
cd "$(dirname "$0")"
dest="$HOME/.local/share/ClaudeDesk"
mkdir -p "$dest/lib"
if [ "$(pwd -P)" != "$(cd "$dest"; pwd -P)" ]; then
 mkdir -p "$dest/electron"
 cp electron/*.js electron/*.json electron/*.html electron/*.py "$dest/electron/"
 cp -R assets *.py *.sh LICENSE* README.md "$dest/"
fi
cd "$dest"
chmod +x start.sh cage.sh start-electron.sh
if [ ! -d qt/PySide6 ]; then python3 -m pip install --target "$dest/qt" PySide6-Essentials==6.10.2; fi
if [ ! -f lib/usr/lib/x86_64-linux-gnu/libxcb-cursor.so.0 ]; then
 tmp=$(mktemp -d)
 (cd "$tmp"; apt-get download libegl1 libxkbcommon-x11-0 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 libxcb-xkb1 libxcb-util1
 for f in ./*.deb; do dpkg-deb -x "$f" "$dest/lib"; done)
fi
if [ "${1:-}" = cage ]; then
 PYTHONPATH="$PWD/qt" LD_LIBRARY_PATH="$PWD/lib/usr/lib/x86_64-linux-gnu" python3 -c "import main"
 ./cage.sh
else
 echo "Installed. Run $dest/start.sh"
fi
