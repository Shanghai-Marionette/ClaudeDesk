#!/bin/sh
# Install a same-user companion to the existing desktop unit.
set -eu
cd "$(dirname "$0")"
unit=$(systemctl list-units --plain --no-legend 'desktop-*.service' | awk '{u=$1} END{if(NR==1)print u}')
[ -n "$unit" ] && [ "$(systemctl show "$unit" -p User --value)" = "$(id -un)" ] || { echo '请先在 Cage 打开 Claude 桌面端'; exit 2; }
id=${unit#desktop-}; id=${id%.service}
case "$id" in ''|*[!a-f0-9]*) exit 3;; esac
runtime=/run/desktop-$id
name=claude-desk-$id.service
if [ "${1:-}" = test ]; then
 exec sudo -n systemd-run --quiet --wait --pipe --collect -p "User=$(id -un)" -p "JoinsNamespaceOf=$unit" -p PrivateTmp=yes --setenv=DISPLAY=:0 --setenv=XAUTHORITY="$runtime/Xauthority" --setenv=DESK_PROFILE="$id" --setenv=HOME="$HOME" --setenv=XDG_RUNTIME_DIR="/run/user/$(id -u)" --setenv=CLAUDE_DESK_STATE="$HOME/.claude-desk-test" /usr/bin/timeout 45 "$PWD/start.sh" --test
fi
if [ "${1:-}" = remove ]; then
 sudo -n systemctl disable --now "$name"
 sudo -n rm -f "/etc/systemd/system/$name"
 sudo -n systemctl daemon-reload
 exit
fi
cat >"$PWD/companion.service" <<EOF
[Unit]
Description=Claude Desk companion
After=$unit
BindsTo=$unit
PartOf=$unit
JoinsNamespaceOf=$unit
[Service]
User=$(id -un)
PrivateTmp=yes
NoNewPrivileges=yes
Environment=DISPLAY=:0
Environment=XAUTHORITY=$runtime/Xauthority
Environment=DESK_PROFILE=$id
Environment=HOME=$HOME
Environment=XDG_RUNTIME_DIR=/run/user/$(id -u)
WorkingDirectory=$PWD
ExecStart=$PWD/start.sh
Restart=on-failure
RestartSec=8s
[Install]
WantedBy=$unit
EOF
sudo -n install -m644 "$PWD/companion.service" "/etc/systemd/system/$name"
sudo -n systemctl daemon-reload
sudo -n systemctl enable --now "$name"
