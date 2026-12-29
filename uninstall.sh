#!/usr/bin/env bash
# Remove the now-playing card. Saved card backups (*.bak) are kept.
set -euo pipefail

app="$HOME/.local/share/now-playing"

systemctl --user disable --now now-playing.service || true
rm -f "$HOME/.config/systemd/user/now-playing.service"
systemctl --user daemon-reload
rm -f "$app/now-playing.py" "$app/card.html"
if [ -d "$app" ] && ! rmdir "$app" 2>/dev/null; then
    echo "Kept $app because it still contains other files."
fi
echo "Removed. You can now delete the Browser source in OBS."
