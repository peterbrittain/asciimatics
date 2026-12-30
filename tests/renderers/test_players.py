import unittest
import os
import json
import tempfile
from asciimatics.renderers import AnsiArtPlayer, AsciinemaPlayer


class TestRendererPlayers(unittest.TestCase):
    def test_ansi_art(self):
        """
        Check that ansi art player works.
        """
        with AnsiArtPlayer(os.path.join(os.path.dirname(__file__), "test.ans"),
                           height=5, width=20) as renderer:
            self.assertEqual(
                str(renderer),
                "This is a test file \n" +
                "with ansi codes...  \n" +
                "                    \n" +
                "                    \n" +
                "                    ")
            self.assertEqual(
                str(renderer),
                "This is a test file \n" +
                "with ansi codes...  \n" +
                "Check               \n" +
                "here 2nd            \n" +
                "                    ")
            self.assertEqual(
                str(renderer),
                "This is a test file \n" +
                "            abab c  \n" +
                "dheck               \n" +
                "here 2nd            \n" +
                "cbdeefghab          ")
            self.assertEqual(
                str(renderer),
                "                    \n" +
                "                    \n" +
                "                    \n" +
                "123                 \n" +
                "                    ")

            # Check images just returns one frame.
            self.assertEqual(len(renderer.images), 1)

        # Test line stripping
        with AnsiArtPlayer(os.path.join(os.path.dirname(__file__), "test2.ans"),
                           height=2, width=10, rate=1, strip=True) as renderer:
            self.assertEqual(str(renderer), "One       \n          ")
            self.assertEqual(str(renderer), "OneTwo    \n          ")
            self.assertEqual(str(renderer), "OneTwoThre\neFourFive ")
            self.assertEqual(str(renderer), "eFourFiveS\nix        ")

    def _write_cast(self, directory, header, events):
        filename = os.path.join(directory, "test.cast")
        with open(filename, "w", encoding="utf-8") as recording:
            for entry in [header, *events]:
                recording.write(json.dumps(entry) + "\n")
        return filename

    def test_asciinema_minimal_header(self):
        """A valid minimal v2 header is metadata, not a timed event."""
        with tempfile.TemporaryDirectory() as directory:
            filename = self._write_cast(
                directory, {"version": 2, "width": 8, "height": 1}, [[0, "o", "Hello"]])
            with AsciinemaPlayer(filename) as renderer:
                self.assertEqual(str(renderer), "Hello   ")
                renderer.reset()
                self.assertEqual(str(renderer), "Hello   ")

    def test_asciinema_final_output_once(self):
        """The final output is rendered once, even after subsequent updates."""
        with tempfile.TemporaryDirectory() as directory:
            filename = self._write_cast(
                directory, {"version": 2, "width": 10, "height": 1, "timestamp": 0},
                [[0, "o", "A"], [0.2, "o", "B"]])
            with AsciinemaPlayer(filename) as renderer:
                # First output is ready, second has not reached its timestamp.
                self.assertEqual(str(renderer), "A         ")
                self.assertEqual(str(renderer), "A         ")
                self.assertEqual(str(renderer), "A         ")
                self.assertEqual(str(renderer), "AB        ")
                for _ in range(3):
                    self.assertEqual(str(renderer), "AB        ")
                renderer.reset()
                self.assertEqual(str(renderer), "A         ")

    def test_asciinema_immediate_final_output_once(self):
        """An event consumed in the same update as EOF must not remain buffered."""
        with tempfile.TemporaryDirectory() as directory:
            filename = self._write_cast(
                directory, {"version": 2, "width": 10, "height": 1, "timestamp": 0},
                [[0, "o", "A"], [0, "o", "B"]])
            with AsciinemaPlayer(filename) as renderer:
                # Allow a frame before checking so this also detects duplicate EOF output
                # independently of the header handling defect.
                str(renderer)
                for _ in range(3):
                    self.assertEqual(str(renderer), "AB        ")

    def test_asciinema_non_output_events(self):
        """Input, marker, resize and unknown event data are not terminal output."""
        with tempfile.TemporaryDirectory() as directory:
            filename = self._write_cast(
                directory, {"version": 2, "width": 20, "height": 1, "timestamp": 0},
                [[0, "o", "A"], [0, "i", "INPUT"], [0, "m", "MARK"],
                 [0, "r", "10x5"], [0, "?", "OTHER"], [0.25, "i", "LATE"],
                 [0.3, "o", "B"]])
            with AsciinemaPlayer(filename) as renderer:
                str(renderer)
                for _ in range(3):
                    self.assertEqual(str(renderer), "A                   ")
                for _ in range(5):
                    str(renderer)
                self.assertEqual(str(renderer), "AB                  ")

    def test_asciinema_osc_st_terminator(self):
        """ST-terminated OSC events must not stall playback or swallow later output."""
        with tempfile.TemporaryDirectory() as directory:
            filename = self._write_cast(
                directory,
                {"version": 2, "width": 20, "height": 2, "timestamp": 0},
                [
                    [0, "o", "hi\x1b]0;Title\x1b\\"],
                    [0, "o", "second\r\n"],
                    [0, "o", "third\x07end"],
                    [0, "o", "\x1b]8;;https://example.com\x1b\\ok\x1b]8;;\x1b\\!"],
                ])
            with AsciinemaPlayer(filename) as renderer:
                self.assertEqual(
                    str(renderer),
                    "hisecond            \nthirdendok!         ")

    def test_asciinema(self):
        """
        Check that asciinema  player works.
        """
        with AsciinemaPlayer(os.path.join(os.path.dirname(__file__), "test.rec"), max_delay=0.1) as renderer:
            self.assertEqual(renderer.max_height, 18)
            self.assertEqual(renderer.max_width, 134)

            # Check can play the file to the end.
            for _ in range(700):
                a = str(renderer)
            self.assertEqual(a,
                "~/asciimatics/samples $ ls                                                                                                            \n" +
                "256colour.py   colour_globe.gif  fireworks.py    images.py        mapscache     plasma.py       rendering.py  test2.rec               \n" +
                "bars.py        contact_list.py   forms.log       interactive.py   noise.py      player.py       simple.py     tests.py                \n" +
                "basics.py      credits.py        forms.py        julia.py         pacman.png    python.png      tab_demo.py   top.py                  \n" +
                "bg_colours.py  experimental.py   globe.gif       kaleidoscope.py  pacman.py     quick_model.py  terminal.py   treeview.py             \n" +
                "cogs.py        fire.py           grumpy_cat.jpg  maps.py          particles.py  ray_casting.py  test.rec      xmas.py                 \n" +
                "~/asciimatics/samples $                                                                                                               \n" +
                "exit                                                                                                                                  \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      \n" +
                "                                                                                                                                      ")

            # Check images just returns one frame.
            self.assertEqual(len(renderer.images), 1)

        # Check for unsupported format
        with self.assertRaises(RuntimeError):
            with AsciinemaPlayer(os.path.join(os.path.dirname(__file__), "test_bad.rec")) as renderer:
                pass


if __name__ == '__main__':
    unittest.main()
