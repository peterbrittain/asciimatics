import unittest
from asciimatics.constants import ASCII_LINE, SINGLE_LINE
from asciimatics.renderers import BarChart, VBarChart
from asciimatics.screen import Screen


# Internal test function for rendering
def fn(x):
    return lambda: x


class TestBarChart(unittest.TestCase):
    def test_live_values(self):
        """The bar and its label share one sample, even above the scale."""
        samples = iter([12, 3, 0, 1.5])
        chart = BarChart(1, 8, [lambda: next(samples)], scale=8, axes=BarChart.NONE,
                         border=False, show_values=True)
        for expected in ("######12", "##3     ", "        ", "#       "):
            self.assertEqual(str(chart), expected)

    def test_values_preserve_gradient(self):
        gradient = [(11, Screen.COLOUR_BLUE, Screen.COLOUR_WHITE), (12, Screen.COLOUR_RED)]
        plain = BarChart(7, 19, [fn(12)], scale=12, gradient=gradient)
        chart = BarChart(7, 19, [fn(12)], scale=12, gradient=gradient, show_values=True)
        image, colours = chart.rendered_text
        self.assertIn("##########12", image[2])
        self.assertEqual(colours, plain.rendered_text[1])

    def test_defaults(self):
        renderer = BarChart(7, 17, [fn(10), fn(5)])
        expected = (
            "╔═══════════════╗\n"
            "║               ║\n"
            "║  │##########  ║\n"
            "║  │            ║\n"
            "║  │#####       ║\n"
            "║               ║\n"
            "╚═══════════════╝")
        self.assertEqual(str(renderer), expected)
        self.assertEqual("\n".join(renderer.images[0]), expected)

    def test_values_above_scale(self):
        """Values beyond the scale stop at the plot edge, not the canvas edge."""
        options = [
            {},
            {"axes": BarChart.BOTH, "labels": True, "intervals": 2},
            {"keys": ["first", "second"]},
            {"gradient": [(5, Screen.COLOUR_GREEN), (10, Screen.COLOUR_RED)]},
            {"border": False, "axes": BarChart.NO_AXIS},
        ]
        for height in (7, 12):
            for extra in options:
                with self.subTest(height=height, options=extra):
                    expected = BarChart(height, 30, [fn(10), fn(5)], scale=10,
                                        colour=[Screen.COLOUR_RED, Screen.COLOUR_BLUE],
                                        bg=Screen.COLOUR_YELLOW, **extra)
                    actual = BarChart(height, 30, [fn(100), fn(5)], scale=10,
                                      colour=[Screen.COLOUR_RED, Screen.COLOUR_BLUE],
                                      bg=Screen.COLOUR_YELLOW, **extra)
                    self.assertEqual(actual.rendered_text, expected.rendered_text)

    def test_above_default_scale(self):
        renderer = BarChart(7, 17, [fn(100), fn(5)])
        expected = BarChart(7, 17, [fn(10), fn(5)])
        self.assertEqual(renderer.rendered_text, expected.rendered_text)

    def test_clipped_bar_animation(self):
        """A clipped frame must not change later frames or sample a value twice."""
        values = iter([100, 5, 0, -1, 10])
        renderer = BarChart(7, 17, [lambda: next(values)], scale=10)
        for value in (10, 5, 0, -1, 10):
            expected = BarChart(7, 17, [fn(value)], scale=10)
            self.assertEqual(renderer.rendered_text, expected.rendered_text)

    def test_styles(self):
        renderer = BarChart(7, 17, [fn(10), fn(5)])
        renderer.border_style = SINGLE_LINE
        self.assertEqual(
            str(renderer),
            "┌───────────────┐\n"
            "│               │\n"
            "│  │##########  │\n"
            "│  │            │\n"
            "│  │#####       │\n"
            "│               │\n"
            "└───────────────┘")

        renderer.border_style = ASCII_LINE
        renderer.axes_style = ASCII_LINE
        renderer.reset()
        self.assertEqual(
            str(renderer),
            "+---------------+\n"
            "|               |\n"
            "|  |##########  |\n"
            "|  |            |\n"
            "|  |#####       |\n"
            "|               |\n"
            "+---------------+")

        # Trivial tests for properties
        self.assertEqual(renderer.axes_style, ASCII_LINE)
        self.assertEqual(renderer.border_style, ASCII_LINE)

    def test_args_no_scale(self):
        renderer = BarChart(3, 10, [fn(10), fn(5)], char='=', border=False, axes=BarChart.NO_AXIS)
        self.assertEqual(
                str(renderer),
                "==========\n" +
                "          \n" +
                "=====     ")

        renderer = BarChart(7, 16, [fn(10), fn(5)], char='=', axes=BarChart.NO_AXIS)
        self.assertEqual(
            str(renderer),
            "╔══════════════╗\n"
            "║              ║\n"
            "║  ==========  ║\n"
            "║              ║\n"
            "║  =====       ║\n"
            "║              ║\n"
            "╚══════════════╝")

        renderer = BarChart(7, 17, [fn(10), fn(5)], char='=', axes=BarChart.Y_AXIS)
        self.assertEqual(
            str(renderer),
            "╔═══════════════╗\n"
            "║               ║\n"
            "║  │==========  ║\n"
            "║  │            ║\n"
            "║  │=====       ║\n"
            "║               ║\n"
            "╚═══════════════╝")

        renderer = BarChart(8, 17, [fn(10), fn(5)], char='=', axes=BarChart.BOTH)
        self.assertEqual(
            str(renderer),
            "╔═══════════════╗\n"
            "║               ║\n"
            "║  │==========  ║\n"
            "║  │            ║\n"
            "║  │=====       ║\n"
            "║  └──────────  ║\n"
            "║               ║\n"
            "╚═══════════════╝")

        renderer = BarChart(
            8, 21, [fn(10), fn(5)], char='=', axes=BarChart.BOTH,
            keys=['a', 'bbb'])
        self.assertEqual(
            str(renderer),
            "╔═══════════════════╗\n"
            "║                   ║\n"
            "║    a │==========  ║\n"
            "║      │            ║\n"
            "║  bbb │=====       ║\n"
            "║      └──────────  ║\n"
            "║                   ║\n"
            "╚═══════════════════╝")

        renderer = BarChart(
            9, 21, [fn(10), fn(5)], char='=', axes=BarChart.BOTH,
            keys=['a', 'bbb'], labels=True)
        self.assertEqual(
            str(renderer),
            "╔═══════════════════╗\n"
            "║                   ║\n"
            "║    a │==========  ║\n"
            "║      │            ║\n"
            "║  bbb │=====       ║\n"
            "║      └──────────  ║\n"
            "║       0       10  ║\n"
            "║                   ║\n"
            "╚═══════════════════╝")

        renderer = BarChart(
            9, 21, [fn(10), fn(4)], char='=', axes=BarChart.BOTH,
            keys=['a', 'bbb'], labels=True, intervals=5)
        self.assertEqual(
            str(renderer),
            "╔═══════════════════╗\n"
            "║                   ║\n"
            "║    a │==========  ║\n"
            "║      │    │       ║\n"
            "║  bbb │====│       ║\n"
            "║      └────┴─────  ║\n"
            "║       0   5   10  ║\n"
            "║                   ║\n"
            "╚═══════════════════╝")

        renderer = BarChart(
            8, 21, [fn(10), fn(4)], char='=', axes=BarChart.BOTH,
            keys=['a', 'bbb'], labels=True, intervals=5, gap=0)
        self.assertEqual(
            str(renderer),
            "╔═══════════════════╗\n"
            "║                   ║\n"
            "║    a │==========  ║\n"
            "║  bbb │====│       ║\n"
            "║      └────┴─────  ║\n"
            "║       0   5   10  ║\n"
            "║                   ║\n"
            "╚═══════════════════╝")

    def test_scale(self):
        renderer = BarChart(5, 41, [fn(5), fn(10)], scale=10.0, axes=BarChart.BOTH,
                            intervals=2.5, labels=True, border=False)
        self.assertEqual(
            str(renderer),
            # 1234567890123456789!12345678901234567890
            "│####################         │          \n" +
            "│         │         │         │          \n" +
            "│########################################\n" +
            "└─────────┴─────────┴─────────┴──────────\n" +
            " 0       2.5       5.0       7.5     10.0")

    def test_gradients(self):
        gradients = [
            (2, Screen.COLOUR_GREEN, Screen.COLOUR_BLUE),
            (4, Screen.COLOUR_YELLOW),
            (5, Screen.COLOUR_RED),
        ]

        renderer = BarChart(
            3, 5, [fn(5), fn(3), fn(1)], border=False, axes=BarChart.NO_AXIS,
            gap=0, gradient=gradients)

        self.assertEqual(
            renderer.rendered_text,
            (   # 12345
                ['#####', '###  ', '#    '],
                [
                    [   # First bar colour sets
                        (2, 2, 4),     # 2 ticks of green with blue background
                        (2, 2, 4),
                        (3, 2, 0),     # 2 ticks of yellow with black background
                        (3, 2, 0),
                        (1, 2, 0)      # 1 tick of red with black background
                    ],
                    [   # Second bar colour sets
                        (2, 2, 4),     # 2 ticks of green with blue background
                        (2, 2, 4),
                        (3, 2, 0),     # 2 ticks of yellow with black background
                        (None, 0, 0),  # 2 ticks empty
                        (None, 0, 0),
                    ],
                    [   # Third bar colour sets
                        (2, 2, 4),     # 1 tick of green with blue background
                        (None, 0, 0),  # 4 ticks empty
                        (None, 0, 0),
                        (None, 0, 0),
                        (None, 0, 0),
                    ],
                ]
            )
        )

        # Check for bad gradient
        with self.assertRaises(ValueError):
            renderer = BarChart(
            3, 5, [fn(5), fn(3), fn(1)], border=False, axes=BarChart.NO_AXIS,
            gap=0, gradient=[(0,1,2,3), (1,2,3,4)])


class TestVBarChart(unittest.TestCase):
    def test_live_values(self):
        """Centre the value on the highest filled row, including clipped bars."""
        samples = iter([2, 10, 0])
        chart = VBarChart(3, 4, [lambda: next(samples)], scale=3, axes=VBarChart.NONE,
                          border=False, show_values=True)
        self.assertEqual(str(chart), "    \n#2##\n####")
        self.assertEqual(str(chart), "#10#\n####\n####")
        self.assertEqual(str(chart), "    \n    \n    ")

    def test_values_too_wide(self):
        """Do not overwrite an adjacent bar with part of a number."""
        chart = VBarChart(2, 2, [fn(10), fn(1)], gap=0, axes=VBarChart.NONE,
                          border=False, show_values=True)
        self.assertEqual(str(chart), "# \n#1")

    def test_defaults(self):
        renderer = VBarChart(15, 9, [fn(10), fn(5)])
        expected = (
            "╔═══════╗\n"
            "║       ║\n"
            "║  #    ║\n"   # 1
            "║  #    ║\n"   # 2
            "║  #    ║\n"   # 3
            "║  #    ║\n"   # 4
            "║  #    ║\n"   # 5
            "║  # #  ║\n"   # 6
            "║  # #  ║\n"   # 7
            "║  # #  ║\n"   # 8
            "║  # #  ║\n"   # 9
            "║  # #  ║\n"   # 10
            "║  ───  ║\n"
            "║       ║\n"
            "╚═══════╝")
        self.assertEqual(str(renderer), expected)
        self.assertEqual("\n".join(renderer.images[0]), expected)

    def test_args_no_scale(self):
        renderer = VBarChart(10, 3, [fn(10), fn(5)], border=False, axes=BarChart.NO_AXIS)
        self.assertEqual(
            str(renderer),
            "#  \n" +      # 1
            "#  \n" +      # 2
            "#  \n" +      # 3
            "#  \n" +      # 4
            "#  \n" +      # 5
            "# #\n" +      # 6
            "# #\n" +      # 7
            "# #\n" +      # 8
            "# #\n" +      # 9
            "# #")         # 10

        renderer = VBarChart(14, 9, [fn(10), fn(5)], char="*", axes=BarChart.NO_AXIS)
        self.assertEqual(
            str(renderer),
            "╔═══════╗\n" +
            "║       ║\n" +
            "║  *    ║\n" +   # 1
            "║  *    ║\n" +   # 2
            "║  *    ║\n" +   # 3
            "║  *    ║\n" +   # 4
            "║  *    ║\n" +   # 5
            "║  * *  ║\n" +   # 6
            "║  * *  ║\n" +   # 7
            "║  * *  ║\n" +   # 8
            "║  * *  ║\n" +   # 9
            "║  * *  ║\n" +   # 10
            "║       ║\n"
            "╚═══════╝")

        renderer = VBarChart(15, 9, [fn(10), fn(5)], char="*", axes=BarChart.X_AXIS)
        self.assertEqual(
            str(renderer),
            "╔═══════╗\n" +
            "║       ║\n" +
            "║  *    ║\n" +   # 1
            "║  *    ║\n" +   # 2
            "║  *    ║\n" +   # 3
            "║  *    ║\n" +   # 4
            "║  *    ║\n" +   # 5
            "║  * *  ║\n" +   # 6
            "║  * *  ║\n" +   # 7
            "║  * *  ║\n" +   # 8
            "║  * *  ║\n" +   # 9
            "║  * *  ║\n" +   # 10
            "║  ───  ║\n"
            "║       ║\n"
            "╚═══════╝")

        renderer = VBarChart(15, 10, [fn(10), fn(5)], char="*", axes=BarChart.BOTH_AXES)
        self.assertEqual(
            str(renderer),
            "╔════════╗\n" +
            "║        ║\n" +
            "║  │*    ║\n" +   # 1
            "║  │*    ║\n" +   # 2
            "║  │*    ║\n" +   # 3
            "║  │*    ║\n" +   # 4
            "║  │*    ║\n" +   # 5
            "║  │* *  ║\n" +   # 6
            "║  │* *  ║\n" +   # 7
            "║  │* *  ║\n" +   # 8
            "║  │* *  ║\n" +   # 9
            "║  │* *  ║\n" +   # 10
            "║  └───  ║\n"
            "║        ║\n"
            "╚════════╝")

        renderer = VBarChart(
            16, 10, [fn(10), fn(5)], char="*", axes=BarChart.BOTH_AXES,
            keys=['a', 'b'])
        self.assertEqual(
            str(renderer),
            "╔════════╗\n" +
            "║        ║\n" +
            "║  │*    ║\n" +   # 1
            "║  │*    ║\n" +   # 2
            "║  │*    ║\n" +   # 3
            "║  │*    ║\n" +   # 4
            "║  │*    ║\n" +   # 5
            "║  │* *  ║\n" +   # 6
            "║  │* *  ║\n" +   # 7
            "║  │* *  ║\n" +   # 8
            "║  │* *  ║\n" +   # 9
            "║  │* *  ║\n" +   # 10
            "║  └───  ║\n"
            "║   a b  ║\n"
            "║        ║\n"
            "╚════════╝")

        renderer = VBarChart(
            16, 13, [fn(10), fn(5)], char="*", axes=BarChart.BOTH_AXES,
            keys=['a', 'b'], labels=True)
        self.assertEqual(
            str(renderer),
            "╔═══════════╗\n" +
            "║           ║\n" +
            "║   10│*    ║\n" +   # 1
            "║     │*    ║\n" +   # 2
            "║     │*    ║\n" +   # 3
            "║     │*    ║\n" +   # 4
            "║     │*    ║\n" +   # 5
            "║     │* *  ║\n" +   # 6
            "║     │* *  ║\n" +   # 7
            "║     │* *  ║\n" +   # 8
            "║     │* *  ║\n" +   # 9
            "║    0│* *  ║\n" +   # 10
            "║     └───  ║\n"
            "║      a b  ║\n"
            "║           ║\n"
            "╚═══════════╝")

        renderer = VBarChart(
            16, 13, [fn(10), fn(4)], char="*", axes=BarChart.BOTH_AXES,
            keys=['a', 'b'], labels=True, intervals=5)
        self.assertEqual(
            str(renderer),
            "╔═══════════╗\n" +
            "║           ║\n" +
            "║   10├*──  ║\n" +   # 1
            "║     │*    ║\n" +   # 2
            "║     │*    ║\n" +   # 3
            "║     │*    ║\n" +   # 4
            "║     │*    ║\n" +   # 5
            "║    5├*──  ║\n" +   # 6
            "║     │* *  ║\n" +   # 7
            "║     │* *  ║\n" +   # 8
            "║     │* *  ║\n" +   # 9
            "║    0│* *  ║\n" +   # 10
            "║     └───  ║\n"
            "║      a b  ║\n"
            "║           ║\n"
            "╚═══════════╝")

        renderer = VBarChart(
            16, 12, [fn(10), fn(4)], char="*", axes=BarChart.BOTH_AXES,
            keys=['a', 'b'], labels=True, intervals=5, gap=0)
        self.assertEqual(
            str(renderer),
            "╔══════════╗\n" +
            "║          ║\n" +
            "║   10├*─  ║\n" +   # 1
            "║     │*   ║\n" +   # 2
            "║     │*   ║\n" +   # 3
            "║     │*   ║\n" +   # 4
            "║     │*   ║\n" +   # 5
            "║    5├*─  ║\n" +   # 6
            "║     │**  ║\n" +   # 7
            "║     │**  ║\n" +   # 8
            "║     │**  ║\n" +   # 9
            "║    0│**  ║\n" +   # 10
            "║     └──  ║\n"
            "║      ab  ║\n"
            "║          ║\n"
            "╚══════════╝")

    def test_scale(self):
        renderer = VBarChart(
            11, 6, [fn(15), fn(5)], axes=BarChart.BOTH, labels=True,
            intervals=10, border=False, scale=20, gap=0)
        self.assertEqual(
            str(renderer),
            " 20├──\n" +   # 10
            "   │  \n" +   # 9
            "   │# \n" +   # 8
            "   │# \n" +   # 7
            "   │# \n" +   # 6
            " 10├#─\n" +   # 5
            "   │# \n" +   # 4
            "   │##\n" +   # 3
            "   │##\n" +   # 2
            "  0│##\n" +   # 1
            "   └──")

        renderer = VBarChart(
            11, 7, [fn(1.5), fn(0.5)], axes=BarChart.BOTH, labels=True,
            intervals=0.5, border=False, scale=2.0, gap=0)
        self.assertEqual(
            str(renderer),
            ' 2.0├──\n' +  # 10
            '    │  \n' +  # 9
            ' 1.5├#─\n' +  # 8
            '    │# \n' +  # 7
            '    │# \n' +  # 6
            ' 1.0├#─\n' +  # 5
            '    │# \n' +  # 4
            ' 0.5├#─\n' +  # 3
            '    │##\n' +  # 2
            '   0│##\n' +  # 1
            '    └──')

    def test_gradients(self):
        gradients = [
            (2, Screen.COLOUR_GREEN, Screen.COLOUR_BLUE),
            (4, Screen.COLOUR_YELLOW),
            (5, Screen.COLOUR_RED),
        ]

        renderer = VBarChart(
            5, 3, [fn(5), fn(3), fn(1)], border=False, axes=BarChart.NO_AXIS,
            gap=0, gradient=gradients)

        # Gradient vertical bar chart, 3 bars turns into 5 rows:
        #
        #        R00
        #        Y00
        #        GG0    <- background on Green squares is Blue
        #        GG0
        #        GGG
        #
        self.assertEqual(
            renderer.rendered_text,
            (
                ['#  ', '#  ', '## ', '## ', '###'],
                [
                    [
                        (1, 2, 0),
                        (None, 0, 0),
                        (None, 0, 0)
                    ],
                    [
                        (3, 2, 0),
                        (None, 0, 0),
                        (None, 0, 0)
                    ],
                    [
                        (2, 2, 4),
                        (2, 2, 4),
                        (None, 0, 0)
                    ],
                    [
                        (2, 2, 4),
                        (2, 2, 4),
                        (None, 0, 0)
                    ],
                    [
                        (2, 2, 4),
                        (2, 2, 4),
                        (2, 2, 4)
                    ]
                ]
            )
        )


if __name__ == '__main__':
    unittest.main()
