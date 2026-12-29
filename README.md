# OBS Now Playing

A small now-playing card for OBS on Linux. It shows the song, artist and album art from Spotify, and hides itself when the music stops.

![The now-playing card](docs/card.png)

- No Spotify login or API key
- Works without an OBS plugin, so OBS updates are less likely to break it
- Only reachable from your own PC

## Requirements

- Linux with systemd
- The Spotify desktop app
- OBS Studio with browser sources
- Python 3 with PyGObject (`python-gobject` on Arch, `python3-gi` on Debian and Ubuntu, `python3-gobject` on Fedora)

Developed on CachyOS with KDE Plasma. Other distributions are untested.

## Install

From this folder, run:

```bash
./install.sh
```

This copies the files into `~/.local/share/now-playing` and starts a user service that runs whenever you log in. It doesn't need `sudo`.

Then add a **Browser** source in OBS:

| Setting | Value |
|---|---|
| Local file | Unticked |
| URL | `http://127.0.0.1:8974/` |
| Width | `600` |
| Height | `140` |

## Change the look

Edit the colours and font at the top of `~/.local/share/now-playing/card.html`. Then open the source's properties in OBS and click **Refresh cache of current page**.

Running `install.sh` again replaces the card, but saves a copy of yours first.

## Settings

Run `systemctl --user edit now-playing.service` and add the settings you want to change:

```ini
[Service]
Environment=NOW_PLAYING_PORT=9000
Environment=NOW_PLAYING_PLAYER=vlc
```

Then run `systemctl --user restart now-playing.service`. If you change the port, update the URL in OBS too.

`NOW_PLAYING_PLAYER` is the last part of the player's MPRIS name. To list the players that are running:

```bash
busctl --user list | grep org.mpris.MediaPlayer2
```

Only Spotify has been tested. Players that supply album art as a local file will show the card without art.

## Troubleshooting

- **The card doesn't appear:** make sure Spotify is playing, then open `http://127.0.0.1:8974/state` in a browser. It should show the current song.
- **The page doesn't load:** check the service with `systemctl --user status now-playing.service`.

## How it works

`now-playing.py` reads the current song from Spotify over MPRIS, the standard Linux media player interface, and serves it on `127.0.0.1`. `card.html` checks for changes every second. Album art loads directly from Spotify's servers.

## Uninstall

```bash
./uninstall.sh
```

## Run the tests

```bash
python3 -m unittest discover tests
```

This project is not affiliated with Spotify or OBS.

## AI disclosure

Claude, an AI assistant made by Anthropic, was used as a tool to assist in developing this project.

## Licence

[MIT](LICENSE)
