#!/bin/bash
# Build a native, ad-hoc signed, user-local macOS app. No sudo or login hooks.
set -euo pipefail
cd "$(dirname "$0")"
if [[ "$(uname -s)" != Darwin ]]; then echo "Run on macOS 13 or newer."; exit 2; fi
py="${PYTHON:-python3}"
"$py" -c 'import sys; assert (3,11) <= sys.version_info[:2] <= (3,13), "Python 3.11–3.13 required"'
out="${CLAUDEDESK_OUT:-$PWD/dist}"
if [[ -e "$out/ClaudeDesk.app" ]]; then echo "Move the existing ClaudeDesk.app out of $out before building."; exit 2; fi
work="$(mktemp -d "${TMPDIR:-/tmp}/claudedesk.XXXXXXXX")"
trap 'rm -rf -- "$work"' EXIT
"$py" -m venv "$work/env"
export PATH="$work/env/bin:$PATH"
python -m pip install --disable-pip-version-check --only-binary=:all: Pillow==11.3.0 PySide6-Essentials==6.10.2 pyobjc-framework-Quartz==11.1 pyobjc-framework-Cocoa==11.1 pyobjc-core==11.1 PyInstaller==6.19.0
python -m unittest -v test_mac
python -m PyInstaller --windowed --onedir --name ClaudeDesk --osx-bundle-identifier io.github.Shanghai-Marionette.ClaudeDesk \
  --distpath "$out" --workpath "$work/build" --specpath "$work" --log-level WARN \
  --add-data "$PWD/assets:assets" --add-data "$PWD/LICENSE-art:." --add-data "$PWD/LICENSE-claude:." \
  --add-data "$PWD/LICENSE-observer:." --add-data "$PWD/README.md:." --add-data "$PWD/notices:notices" \
  --hidden-import Quartz.CoreGraphics --icon "$PWD/avatar.png" "$PWD/main.py"
bundle="$out/ClaudeDesk.app"
binary="$bundle/Contents/MacOS/ClaudeDesk"
/usr/bin/plutil -replace LSUIElement -bool true "$bundle/Contents/Info.plist"
/usr/bin/codesign --force --sign - "$bundle"
/usr/bin/codesign --verify --deep --strict "$bundle"
export CLAUDE_DESK_STATE="$work/sample"
mkdir -p "$CLAUDE_DESK_STATE"
echo '{"session_id":"demo","context_window":{"used_percentage":38},"rate_limits":{"five_hour":{"used_percentage":24}}}' | "$binary" --mac-status
python -c 'import os,pathlib,json; assert json.loads((pathlib.Path(os.environ["CLAUDE_DESK_STATE"])/"status.json").read_text())["quota"]["five_hour"]["used_percentage"] == 24'
"$binary" --mac-check
test -f "$CLAUDE_DESK_STATE/smoke-ok"
/usr/bin/ditto -c -k --sequesterRsrc --keepParent "$bundle" "$out/ClaudeDesk-macOS-$(uname -m).zip"
echo "Built and checked $bundle"
