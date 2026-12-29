#!/usr/bin/env python3
"""Serve Spotify's current song to an OBS browser source (this PC only)."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from gi.repository import Gio, GLib

PORT = int(os.environ.get("NOW_PLAYING_PORT", "8974"))
PLAYER = "org.mpris.MediaPlayer2." + os.environ.get("NOW_PLAYING_PLAYER", "spotify")
CARD = Path(__file__).with_name("card.html")
HIDDEN = {"playing": False}


def to_state(props):
    meta = props.get("Metadata") or {}
    title = meta.get("xesam:title") or ""
    if props.get("PlaybackStatus") != "Playing" or not title:
        return HIDDEN
    if "/ad/" in str(meta.get("mpris:trackid", "")):
        return HIDDEN
    art = meta.get("mpris:artUrl") or ""
    return {
        "playing": True,
        "title": title,
        "artist": ", ".join(meta.get("xesam:artist") or []),
        "art": art if art.startswith("https://") else "",
    }


def read_state():
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION)
        reply = bus.call_sync(
            PLAYER, "/org/mpris/MediaPlayer2",
            "org.freedesktop.DBus.Properties", "GetAll",
            GLib.Variant("(s)", ("org.mpris.MediaPlayer2.Player",)),
            GLib.VariantType("(a{sv})"), Gio.DBusCallFlags.NO_AUTO_START, 1000)
        return to_state(reply.unpack()[0])
    except GLib.Error:  # Spotify is closed or not answering
        return HIDDEN


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host") not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}"):
            return self.send_error(403)
        path = self.path.split("?")[0]
        if path == "/":
            body, kind = CARD.read_bytes(), "text/html; charset=utf-8"
        elif path == "/state":
            body, kind = json.dumps(read_state()).encode(), "application/json"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
