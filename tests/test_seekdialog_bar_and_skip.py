# coding=utf-8
"""
The player overlay's seek bar geometry and skip steps - lib/windows/seekdialog.py.

Two things a theme can now influence without touching playback: where the seek bar sits (the time bubble,
the preview and the chapter strip follow it), and whether the skip buttons say how far their next press jumps.
The second must agree with what the press then actually does, including when the direction is reversed.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

from kodienv import ENV

ENV.abort_requested = True
from lib.templating.core import engine  # noqa: E402
from lib.windows.seekdialog import SeekDialog  # noqa: E402

from .base import KodiTestCase  # noqa: E402

KODI_STEPS = {"negative": [-10000, -30000, -60000, -180000], "positive": [10000, 30000, 60000, 180000]}


def seekDialog(steps=None):
    """A SeekDialog without Kodi or a player behind it."""
    dlg = SeekDialog.__new__(SeekDialog)
    dlg.properties = {}
    dlg.setProperty = lambda key, value: dlg.properties.__setitem__(key, value)
    dlg.skipSteps = steps or KODI_STEPS
    dlg.resetSkipSteps()
    return dlg


class ThemedEngineTestCase(KodiTestCase):
    def setUp(self):
        super(ThemedEngineTestCase, self).setUp()
        self._theme = engine.theme
        engine.theme = None

    def tearDown(self):
        engine.theme = self._theme
        super(ThemedEngineTestCase, self).tearDown()


class SeekBarGeometryTest(ThemedEngineTestCase):
    def test_without_a_theme_the_bar_spans_the_screen(self):
        dlg = seekDialog()
        self.assertEqual((0, 1920), (dlg.barX, dlg.barWidth))

    def test_a_theme_can_inset_it(self):
        engine.theme = {"player": {"seek_bar": {"x": 60, "width": 1800}}}
        dlg = seekDialog()
        self.assertEqual((60, 1800), (dlg.barX, dlg.barWidth))

    def test_the_time_bubble_is_centred_on_its_indicator(self):
        dlg = seekDialog()
        self.assertEqual(-50, dlg.selectionBoxX(960))

    def test_the_time_bubble_stays_inside_the_full_width_bar(self):
        """The numbers the overlay has always used: flush left at 0, flush right at 1920."""
        dlg = seekDialog()
        self.assertEqual(0, dlg.selectionBoxX(0))
        self.assertEqual(-50, dlg.selectionBoxX(51))
        self.assertEqual(-50, dlg.selectionBoxX(1869))
        self.assertEqual(-51, dlg.selectionBoxX(1871))
        self.assertEqual(-100, dlg.selectionBoxX(1920))

    def test_the_time_bubble_stays_inside_an_inset_bar(self):
        engine.theme = {"player": {"seek_bar": {"x": 60, "width": 1800}}}
        dlg = seekDialog()
        self.assertEqual(0, dlg.selectionBoxX(0))
        self.assertEqual(-50, dlg.selectionBoxX(900))
        self.assertEqual(-100, dlg.selectionBoxX(1800))


class SkipStepPreviewTest(ThemedEngineTestCase):
    def press(self, dlg, direction):
        """What the label promised before the press, and what the press then did."""
        promised = dlg.peekSkipStep(direction)
        step = dlg.determineSkipStep(direction)
        return promised, step

    def test_seek_steps_without_one_direction_do_not_break_the_dialog(self):
        # Kodi's seek steps are the user's: they can hold forward steps only
        dlg = seekDialog({"negative": [], "positive": [10000, 30000]})
        self.assertEqual(("", "10s"), (dlg.properties["skip.next.back"], dlg.properties["skip.next.forward"]))
        self.assertIsNone(dlg.peekSkipStep("negative"))
        dlg.determineSkipStep("positive")
        self.assertEqual("30s", dlg.properties["skip.next.forward"])

    def test_labels_start_at_the_first_step(self):
        dlg = seekDialog()
        self.assertEqual(("10s", "10s"), (dlg.properties["skip.next.back"], dlg.properties["skip.next.forward"]))

    def test_each_press_forward_jumps_what_the_label_said(self):
        dlg = seekDialog()
        for expected in (10000, 30000, 60000, 180000, 180000):
            promised, step = self.press(dlg, "positive")
            self.assertEqual((expected, expected), (promised, step))

    def test_the_label_moves_on_after_a_press(self):
        dlg = seekDialog()
        dlg.determineSkipStep("positive")
        self.assertEqual("30s", dlg.properties["skip.next.forward"])
        dlg.determineSkipStep("positive")
        self.assertEqual("1m", dlg.properties["skip.next.forward"])
        dlg.determineSkipStep("positive")
        self.assertEqual("3m", dlg.properties["skip.next.forward"])

    def test_reversing_undoes_the_last_jump_and_the_label_says_so(self):
        dlg = seekDialog()
        dlg.determineSkipStep("positive")
        dlg.determineSkipStep("positive")   # now at 30 s
        self.assertEqual("30s", dlg.properties["skip.next.back"])
        promised, step = self.press(dlg, "negative")
        self.assertEqual((30000, -30000), (promised, step))
        promised, step = self.press(dlg, "negative")
        self.assertEqual((10000, -10000), (promised, step))

    def test_each_press_back_jumps_what_the_label_said(self):
        dlg = seekDialog()
        for expected in (10000, 30000, 60000):
            promised, step = self.press(dlg, "negative")
            self.assertEqual((expected, -expected), (promised, step))

    def test_a_reset_returns_the_labels_to_the_first_step(self):
        dlg = seekDialog()
        dlg.determineSkipStep("positive")
        dlg.determineSkipStep("positive")
        dlg.resetSkipSteps()
        self.assertEqual("10s", dlg.properties["skip.next.forward"])

    def test_single_fixed_steps_are_labelled_too(self):
        dlg = seekDialog(SeekDialog.SKIP_STEPS)
        self.assertEqual(("10s", "30s"), (dlg.properties["skip.next.back"], dlg.properties["skip.next.forward"]))
        dlg.determineSkipStep("positive")
        self.assertEqual("30s", dlg.properties["skip.next.forward"])
