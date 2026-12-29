#!/usr/bin/env bash
# Install the now-playing card for the current user. No root needed.
set -euo pipefail

src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
app="$HOME/.local/share/now-playing"
units="$HOME/.config/systemd/user"

if [ "$(id -u)" -eq 0 ]; then
    echo "Run this as your normal user, not with sudo." >&2
    exit 1
fi
if ! /usr/bin/python3 -c 'from gi.repository import Gio' 2>/dev/null; then
    echo "PyGObject for Python 3 is missing. Install it first:" >&2
    echo "  Arch:          sudo pacman -S python-gobject" >&2
    echo "  Debian/Ubuntu: sudo apt install python3-gi" >&2
    echo "  Fedora:        sudo dnf install python3-gobject" >&2
    exit 1
fi

mkdir -p "$app" "$units"
# Keep a copy of a card the user has restyled
if [ -f "$app/card.html" ] && ! cmp -s "$src/card.html" "$app/card.html"; then
    backup="$app/card.html.$(date +%Y%m%d-%H%M%S).bak"
    cp -p "$app/card.html" "$backup"
    echo "Your existing card was different, so it was saved as $backup"
fi
install -m755 "$src/now-playing.py" "$app/now-playing.py"
install -m644 "$src/card.html" "$app/card.html"
install -m644 "$src/now-playing.service" "$units/now-playing.service"

systemctl --user daemon-reload
systemctl --user enable now-playing.service
systemctl --user restart now-playing.service

echo "Installed. In OBS, add a Browser source:"
echo "  URL: http://127.0.0.1:8974/   Width: 600   Height: 140"
