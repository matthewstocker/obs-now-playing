import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "now_playing", Path(__file__).parents[1] / "now-playing.py")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)

SONG = {
    "xesam:title": "Title",
    "xesam:artist": ["One", "Two"],
    "mpris:artUrl": "https://example.com/art.jpg",
}


def state(status="Playing", **changes):
    return app.to_state({"PlaybackStatus": status, "Metadata": {**SONG, **changes}})


class StateTests(unittest.TestCase):
    def test_playing(self):
        self.assertEqual(state(), {
            "playing": True, "title": "Title", "artist": "One, Two",
            "art": "https://example.com/art.jpg"})

    def test_hidden_when_paused_or_stopped(self):
        self.assertEqual(state("Paused"), app.HIDDEN)
        self.assertEqual(state("Stopped"), app.HIDDEN)

    def test_hidden_during_adverts(self):
        self.assertEqual(state(**{"mpris:trackid": "/com/spotify/ad/1"}), app.HIDDEN)

    def test_hidden_without_metadata(self):
        self.assertEqual(app.to_state({}), app.HIDDEN)

    def test_only_https_art(self):
        self.assertEqual(state(**{"mpris:artUrl": "file:///tmp/a.png"})["art"], "")


if __name__ == "__main__":
    unittest.main()
