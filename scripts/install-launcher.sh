#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
mkdir -p "$HOME/.local/share/applications"
cat > "$HOME/.local/share/applications/aula-studio.desktop" <<DESKTOP
[Desktop Entry]
Name=AULA Studio
Comment=Unofficial S75 Pro Linux utility
Exec=/usr/bin/python3 "$root/app/aula_gui.py"
Icon=input-keyboard
Terminal=false
Type=Application
Categories=Settings;Utility;
DESKTOP
