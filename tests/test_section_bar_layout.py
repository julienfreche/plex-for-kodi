# coding=utf-8
"""
The gliding section bar - lib/windows/sectionbar.py and its use in lib/windows/home.py.

A theme with home.section_bar.glide lets Python lay out the section labels and gives the selection marker one
conditional animation per section, so Kodi moves the marker whenever the section list's selection changes.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

import re

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
from lib import util  # noqa: E402
from lib.templating.context import TEMPLATE_CONTEXTS  # noqa: E402
from lib.windows import home, sectionbar  # noqa: E402
from lib.windows.home import HomeWindow  # noqa: E402

from .base import KodiTestCase  # noqa: E402

CONFIG = dict(TEMPLATE_CONTEXTS["themes"]["base"]["home"]["section_bar"], glide=True)
LABELS = ["Home", "Movies", "TV Shows", u"Films en français", "eBooks"]


class LayoutTest(KodiTestCase):
    WIDTHS = [131, 143, 172, 254, 142]

    def setUp(self):
        super(LayoutTest, self).setUp()
        self.slots, self.offsets = sectionbar.layout(self.WIDTHS, CONFIG)

    def test_every_slot_has_the_width_kodi_measured(self):
        self.assertEqual(self.WIDTHS, [width for _, width in self.slots])

    def test_a_row_that_fits_is_centred_and_never_slides(self):
        left = self.slots[0][0]
        right = CONFIG["width"] - (self.slots[-1][0] + self.slots[-1][1])
        self.assertLessEqual(abs(left - right), 1)
        self.assertEqual([0] * len(self.WIDTHS), self.offsets)

    def test_slots_follow_each_other_with_the_gap(self):
        for (x, width), (next_x, _) in zip(self.slots, self.slots[1:]):
            self.assertEqual(x + width + CONFIG["gap"], next_x)

    def test_no_sections_no_slots(self):
        self.assertEqual(([], []), sectionbar.layout([], CONFIG))


class WideRowTest(KodiTestCase):
    """More or longer sections than the bar holds: the row slides with the selection."""
    WIDTHS = [220] * 14

    def setUp(self):
        super(WideRowTest, self).setUp()
        self.slots, self.offsets = sectionbar.layout(self.WIDTHS, CONFIG)
        self.total = self.slots[-1][0] + self.slots[-1][1]
        self.assertGreater(self.total, CONFIG["width"])

    def test_it_starts_at_the_bars_left_edge(self):
        self.assertEqual(0, self.slots[0][0])
        self.assertEqual(0, self.offsets[0])

    def test_every_selected_section_is_inside_the_bar(self):
        for (x, width), offset in zip(self.slots, self.offsets):
            self.assertGreaterEqual(x + offset, 0)
            self.assertLessEqual(x + width + offset, CONFIG["width"])

    def test_the_row_never_leaves_a_gap_at_either_end(self):
        for offset in self.offsets:
            self.assertLessEqual(offset, 0)
            self.assertGreaterEqual(self.total + offset, CONFIG["width"])
        self.assertEqual(CONFIG["width"], self.total + self.offsets[-1])

    def test_a_section_in_the_middle_is_centred(self):
        x, width = self.slots[7]
        self.assertAlmostEqual(CONFIG["width"] / 2.0, x + width / 2.0 + self.offsets[7], delta=1)

    def test_only_sections_that_move_the_row_get_a_slide(self):
        condition = "Integer.IsEqual(Container(101).CurrentItem,{0})"
        animations = sectionbar.stripAnimations(self.offsets, condition)
        self.assertEqual(len([o for o in self.offsets if o]), len(animations))
        self.assertIn("effect=slide end={0},0 ".format(self.offsets[-1]), animations[-1][1])
        self.assertIn("condition=Integer.IsEqual(Container(101).CurrentItem,14)", animations[-1][1])
        self.assertEqual([], sectionbar.stripAnimations([0, 0, 0], condition))


class MarkerAnimationsTest(KodiTestCase):
    CONDITION = "Integer.IsEqual(Container(101).CurrentItem,{0})"

    def setUp(self):
        super(MarkerAnimationsTest, self).setUp()
        self.slots = [(100, 131), (239, 180)]
        self.anims = sectionbar.markerAnimations(self.slots, 32, 100, self.CONDITION)

    def test_every_part_gets_one_conditional_animation_per_section(self):
        for part in ("left", "body", "stretch", "right"):
            self.assertEqual(["conditional", "conditional"], [event for event, _ in self.anims[part]], part)
            for number, (_, attrs) in enumerate(self.anims[part], 1):
                self.assertIn("condition=Integer.IsEqual(Container(101).CurrentItem,{0})".format(number), attrs)

    def test_the_caps_end_up_at_the_slots_two_ends(self):
        self.assertIn("effect=slide end=239,0 ", self.anims["left"][1][1])
        # drawn at cap + body = 132; the slot ends at 239 + 180 and the cap is 32 wide
        self.assertIn("effect=slide end={0},0 ".format(239 + 180 - 32 - 132), self.anims["right"][1][1])

    def test_the_body_is_stretched_between_the_caps_from_its_left_edge(self):
        self.assertIn("effect=slide end=100,0 ", self.anims["body"][0][1])
        # 131 - 2 * 32 = 67 px of a 100 px image
        self.assertIn("effect=zoom end=67.000,100 center=0,0 ", self.anims["stretch"][0][1])

    def test_only_the_body_is_stretched_so_the_caps_stay_round(self):
        for part in ("left", "body", "right"):
            self.assertNotIn("zoom", " ".join(attrs for _, attrs in self.anims[part]), part)


class PieceAnimationsTest(KodiTestCase):
    """The focused marker: caps and flat pieces that only slide, so it is whole all the way between two slots."""
    CONDITION = "Integer.IsEqual(Container(101).CurrentItem,{0})"
    CAP, FLAT, COUNT = 32, 64, 6

    def positions(self, slots):
        """[(left cap x, right cap x, [x of each flat piece as drawn]) per slot], read from the animations."""
        anims = sectionbar.pieceAnimations(slots, self.CAP, self.COUNT, self.FLAT, self.CONDITION)
        self.assertEqual(self.COUNT, len(anims["flats"]))

        def ends(animations):
            self.assertEqual(len(slots), len(animations))
            out = []
            for number, (event, attrs) in enumerate(animations, 1):
                self.assertEqual("conditional", event)
                self.assertIn("condition=" + self.CONDITION.format(number), attrs)
                self.assertNotIn("zoom", attrs)
                out.append(float(re.search(r"effect=slide end=([-0-9.]+),0 ", attrs).group(1)))
            return out

        flats = [ends(piece) for piece in anims["flats"]]
        # the template draws the flat pieces one cap to the right
        return [(left, right, [piece[index] + self.CAP for piece in flats])
                for index, (left, right) in enumerate(zip(ends(anims["left"]), ends(anims["right"])))]

    def whole(self, left, right, flats, x, width):
        """Caps on the slot's two ends; the flat pieces fill what is between them, and only that."""
        self.assertAlmostEqual(x, left, delta=0.11)
        self.assertAlmostEqual(x + width - self.CAP, right, delta=0.11)
        self.assertAlmostEqual(left + self.CAP, flats[0], delta=0.11)
        self.assertAlmostEqual(right, flats[-1] + self.FLAT, delta=0.11)
        for a, b in zip(flats, flats[1:]):
            self.assertLessEqual(a, b + 0.001)
            self.assertLessEqual(b - a, self.FLAT)

    def test_the_marker_is_a_pill_on_each_slot(self):
        slots = [(100, 128), (236, 131), (375, 420), (803, 250)]
        for (left, right, flats), (x, width) in zip(self.positions(slots), slots):
            self.whole(left, right, flats, x, width)

    def test_no_flat_piece_reaches_under_a_cap(self):
        # on the narrowest slot they would square off the round ends
        (left, right, flats), = self.positions([(100, 128)])
        self.assertEqual([132.0] * self.COUNT, flats)

    def test_the_marker_is_whole_all_the_way_between_two_slots(self):
        # leaving one slot and reaching the other are two slides per part that Kodi adds up
        narrow, wide = (100, 128), (236, 420)
        start, end = self.positions([narrow, wide])
        for step in range(11):
            t = step / 10.0
            mix = lambda a, b: a * (1 - t) + b * t  # noqa: E731
            self.whole(mix(start[0], end[0]), mix(start[1], end[1]),
                       [mix(a, b) for a, b in zip(start[2], end[2])],
                       mix(narrow[0], wide[0]), mix(narrow[1], wide[1]))

    def test_every_theme_has_enough_pieces_for_its_widest_label(self):
        for name, theme in TEMPLATE_CONTEXTS["themes"].items():
            bar = theme.get("home", {}).get("section_bar", {})
            if set(bar) & {"pieces", "min", "max", "cap"}:
                bar = dict(CONFIG, **bar)
                flat = bar["min"] - 2 * bar["cap"]
                self.assertGreater(flat, 0, name)
                self.assertGreaterEqual(bar["pieces"] * flat + 2 * bar["cap"], bar["max"], name)
                self.assertLessEqual(bar["pieces"], sectionbar.MAX_PIECES, name)


class Item(object):
    def __init__(self, label, is_item=True):
        self.label, self.is_item = label, is_item

    def getLabel(self):
        return self.label

    def getProperty(self, name):
        return "1" if name == "item" and self.is_item else ""


class HomeLayoutTest(KodiTestCase):
    WIDTHS = [131, 143, 172, 254, 142]

    def setUp(self):
        super(HomeLayoutTest, self).setUp()
        self.measured = dict((sectionbar.MEASURE_ID + i, w) for i, w in enumerate(self.WIDTHS))
        kodi_window = mock.Mock()
        kodi_window.getControl = lambda cid: mock.Mock(getWidth=lambda: self.measured.get(cid, 0))
        for patch in (mock.patch.object(util.Debouncer, "_start", lambda debouncer: None),
                      mock.patch.object(home.xbmcgui, "Window", lambda win_id: kodi_window)):
            patch.start()
            self.addCleanup(patch.stop)

    def window(self, labels=LABELS):
        win = HomeWindow.__new__(HomeWindow)
        win._winID = 13000
        win._shuttingDown = False
        win.sectionList = [Item(label) for label in labels] + [Item("", is_item=False)] * 3
        win.controls = {}
        win.getControl = lambda control_id: win.controls.setdefault(control_id, mock.Mock())
        win.setProperty = mock.Mock()
        return win

    def theme(self, glide=True, **config):
        config = dict(CONFIG, glide=glide, **config)
        return mock.patch.object(util, "themeValue",
                                 lambda path, default=None: config if path == "home.section_bar" else default)

    def draw(self, win):
        """Kodi draws the window; what was waiting for that runs."""
        win._sectionBarDebouncer.flush()

    def test_nothing_is_touched_in_themes_without_the_bar(self):
        win = self.window()
        with self.theme(glide=False):
            win.layoutSectionBar()
        self.assertEqual({}, win.controls)
        self.assertFalse(hasattr(win, "_sectionBarDebouncer"))

    def test_the_layout_waits_for_kodi_to_size_the_labels(self):
        win = self.window()
        with self.theme():
            win.layoutSectionBar()
        self.assertEqual({}, win.controls)
        self.assertIsNotNone(win._sectionBarDebouncer._pending)

    def test_every_label_variant_is_placed_on_its_slot(self):
        win = self.window()
        with self.theme():
            win.layoutSectionBar()
            self.draw(win)
        slots, _ = sectionbar.layout(self.WIDTHS, CONFIG)
        for index, (x, width) in enumerate(slots):
            for first_id in sectionbar.LABEL_IDS:
                control = win.controls[first_id + index]
                control.setPosition.assert_called_once_with(x, 0)
                control.setWidth.assert_called_once_with(width)
        # the empty filler items of the list get no slot
        self.assertNotIn(sectionbar.LABEL_IDS[0] + len(LABELS), win.controls)

    def test_the_marker_and_the_row_get_their_animations_and_the_bar_is_shown(self):
        win = self.window()
        with self.theme():
            win.layoutSectionBar()
            self.draw(win)
        ids = sectionbar.MARKER_IDS
        for control_id in (ids["left"], ids["body"], ids["right"]) + tuple(ids["stretch"]):
            (animations,), _ = win.controls[control_id].setAnimations.call_args
            self.assertEqual(len(LABELS), len(animations), control_id)
            # away from the bar the marker jumps: its stretch is only right at rest
            self.assertTrue(all("time=0 " in attrs for _, attrs in animations), control_id)
        moving = list(sectionbar.FOCUSED_CAP_IDS.values()) + [
            sectionbar.PIECE_ID + index for index in range(CONFIG["pieces"])]
        for index in moving:
            (animations,), _ = win.controls[index].setAnimations.call_args
            self.assertEqual(len(LABELS), len(animations), index)
            self.assertTrue(all("time=200 " in attrs for _, attrs in animations), index)
        # this row fits: it does not slide
        win.controls[sectionbar.STRIP_ID].setAnimations.assert_called_once_with([])
        win.setProperty.assert_called_once_with("section.bar.ready", "1")

    def test_a_label_kodi_has_not_sized_yet_is_never_laid_out_from(self):
        del self.measured[sectionbar.MEASURE_ID + 3]
        win = self.window()
        with self.theme():
            win.layoutSectionBar()
            for _ in range(20):  # however long Home stays undrawn
                self.draw(win)
            self.assertEqual({}, win.controls)
            win.setProperty.assert_not_called()
            self.assertIsNotNone(win._sectionBarDebouncer._pending)
            self.measured[sectionbar.MEASURE_ID + 3] = 254
            self.draw(win)
        win.setProperty.assert_called_once_with("section.bar.ready", "1")

    def test_the_waits_between_looks_grow_to_two_seconds(self):
        del self.measured[sectionbar.MEASURE_ID]
        win = self.window()
        delays = []
        with self.theme():
            win.layoutSectionBar()
            call = win._sectionBarDebouncer.call
            win._sectionBarDebouncer.call = lambda delay, *args: delays.append(delay) or call(delay, *args)
            for _ in range(10):
                self.draw(win)
        self.assertEqual(sorted(delays), delays)
        self.assertEqual(2.0, delays[-1])
        self.assertGreater(min(delays), 0)

    def test_a_width_that_changes_after_the_layout_is_laid_out_again(self):
        win = self.window()
        with self.theme():
            win.layoutSectionBar()
            self.draw(win)
            self.assertIsNotNone(win._sectionBarDebouncer._pending, "no second look scheduled")
            # Kodi had not re-sized this label yet when it was first read
            self.measured[sectionbar.MEASURE_ID + 1] = 200
            self.draw(win)
        self.assertEqual(2, win.controls[sectionbar.LABEL_IDS[0] + 1].setWidth.call_count)
        win.controls[sectionbar.LABEL_IDS[0] + 1].setWidth.assert_called_with(200)
        # and the second look does not ask for a third
        self.assertIsNone(win._sectionBarDebouncer._pending)

    def test_unchanged_widths_are_not_laid_out_twice(self):
        win = self.window()
        with self.theme():
            win.layoutSectionBar()
            self.draw(win)
            self.draw(win)
        self.assertEqual(1, win.controls[sectionbar.LABEL_IDS[0]].setWidth.call_count)

    def test_no_more_sections_are_laid_out_than_the_theme_draws(self):
        labels = ["Library {0}".format(n) for n in range(30)]
        self.measured = dict((sectionbar.MEASURE_ID + i, 150) for i in range(30))
        win = self.window(labels)
        with self.theme(max_sections=24):
            win.layoutSectionBar()
            self.draw(win)
        self.assertIn(sectionbar.LABEL_IDS[0] + 23, win.controls)
        self.assertNotIn(sectionbar.LABEL_IDS[0] + 24, win.controls)
        # 24 sections of 150 do not fit 1800: the row slides
        (animations,), _ = win.controls[sectionbar.STRIP_ID].setAnimations.call_args
        self.assertTrue(animations)

    def test_a_template_without_the_controls_is_left_alone(self):
        win = self.window()
        kodi_window = mock.Mock()
        kodi_window.getControl = mock.Mock(side_effect=RuntimeError("Non-Existent Control"))
        with self.theme(), mock.patch.object(home.xbmcgui, "Window", lambda win_id: kodi_window):
            win.layoutSectionBar()
            self.draw(win)
        self.assertEqual({}, win.controls)
        self.assertIsNone(win._sectionBarDebouncer._pending)


class ControlIdsTest(KodiTestCase):
    def test_the_id_ranges_do_not_run_into_each_other(self):
        firsts = sorted(sectionbar.LABEL_IDS + (sectionbar.MEASURE_ID,))
        for first, following in zip(firsts, firsts[1:]):
            self.assertGreaterEqual(following - first, sectionbar.MAX_SECTIONS)
        singles = (sectionbar.STRIP_ID, sectionbar.MARKER_IDS["left"], sectionbar.MARKER_IDS["body"],
                   sectionbar.MARKER_IDS["right"]) + tuple(sectionbar.MARKER_IDS["stretch"]) + tuple(
                       range(sectionbar.PIECE_ID, sectionbar.PIECE_ID + sectionbar.MAX_PIECES)) + tuple(
                       sectionbar.FOCUSED_CAP_IDS.values())
        self.assertEqual(len(singles), len(set(singles)))
        for single in singles:
            self.assertFalse(firsts[0] <= single < firsts[-1] + sectionbar.MAX_SECTIONS)

    def test_no_theme_draws_more_sections_than_there_are_ids_for(self):
        for name, theme in TEMPLATE_CONTEXTS["themes"].items():
            bar = theme.get("home", {}).get("section_bar", {})
            self.assertLessEqual(bar.get("max_sections", 0), sectionbar.MAX_SECTIONS, name)
