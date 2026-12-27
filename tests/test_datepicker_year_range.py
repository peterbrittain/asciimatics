"""Regression tests for the DatePicker popup's year choices."""

from datetime import date
from unittest import TestCase
from unittest.mock import MagicMock

from asciimatics.event import KeyboardEvent
from asciimatics.scene import Scene
from asciimatics.screen import Canvas, Screen
from asciimatics.widgets import DatePicker, Frame, Layout


class TestDatePickerYearRange(TestCase):
    """Exercise the popup through the DatePicker keyboard entry point."""

    @staticmethod
    def _make_picker(years):
        screen = MagicMock(spec=Screen, colours=8, unicode_aware=False)
        frame = Frame(Canvas(screen, 10, 40, 0, 0), 10, 40)
        layout = Layout([1])
        frame.add_layout(layout)
        picker = layout.add_widget(DatePicker(name="date", year_range=years))
        frame.fix()
        scene = Scene([frame], duration=-1)
        scene.reset()
        picker.value = date(2017, 6, 15)
        return picker, scene

    def test_uses_configured_year_range(self):
        for years in (range(2016, 2019), range(2017, 2018), range(2013, 2022, 2),
                      range(2000, 2002), range(2030, 2020, -1), None):
            with self.subTest(years=years):
                picker, scene = self._make_picker(years)
                self.assertEqual(picker.year_range, years)
                picker.process_event(KeyboardEvent(Screen.ctrl("m")))
                popup = scene.effects[-1]
                expected = years if years is not None else range(1967, 2067)
                self.assertEqual([value for _, value in popup._years.options], list(expected))
                self.assertEqual(popup._years.value, min(expected, key=lambda year: abs(year - 2017)))
                popup._years.value = expected[-1]
                popup.process_event(KeyboardEvent(Screen.ctrl("m")))
                self.assertEqual(picker.value, date(expected[-1], 6, 15))

    def test_valid_initial_popup_selection(self):
        original = date(2024, 2, 29)
        enter = Screen.ctrl("m")
        for years, close_key, expected in (
            (range(2025, 2027), enter, date(2025, 2, 28)),
            (range(2024, 2027), enter, original),
            (range(2028, 2030), enter, date(2028, 2, 29)),
            (range(2025, 2027), Screen.KEY_ESCAPE, original),
        ):
            with self.subTest(years=years, close_key=close_key):
                picker, scene = self._make_picker(years)
                picker.value = original

                scene.process_event(KeyboardEvent(enter))
                self.assertEqual(len(scene.effects), 2)
                self.assertEqual(picker.value, original)

                scene.process_event(KeyboardEvent(close_key))
                self.assertEqual(len(scene.effects), 1)
                self.assertEqual(picker.value, expected)

    def test_rejects_an_empty_year_range(self):
        picker, _ = self._make_picker(range(0))
        with self.assertRaisesRegex(ValueError, "year_range must contain at least one year"):
            picker.process_event(KeyboardEvent(Screen.ctrl("m")))
