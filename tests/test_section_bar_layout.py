# coding=utf-8
"""
The gliding section bar - lib/windows/sectionbar.py and its use in lib/windows/home.py.

A theme with home.section_bar.glide lets Python lay out the section labels and gives the selection marker one
conditional animation per section, so Kodi moves the marker whenever the section list's selection changes.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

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
        self.slots = sectionbar.layout(self.WIDTHS, CONFIG)

    def test_every_slot_has_the_width_kodi_measured(self):
        self.assertEqual(self.WIDTHS, [width for _, width in self.slots])

    def test_the_row_is_centred_in_the_bar(self):
        left = self.slots[0][0]
        right = CONFIG["width"] - (self.slots[-1][0] + self.slots[-1][1])
        self.assertLessEqual(abs(left - right), 1)

    def test_slots_follow_each_other_with_the_gap(self):
        for (x, width), (next_x, _) in zip(self.slots, self.slots[1:]):
            self.assertEqual(x + width + CONFIG["gap"], next_x)

    def test_no_sections_no_slots(self):
        self.assertEqual([], sectionbar.layout([], CONFIG))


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


class Item(object):
    def __init__(self, label, is_item=True):
        self.label, self.is_item = label, is_item

    def getLabel(self):
        return self.label

    def getProperty(self, name):
        return "1" if name == "item" and self.is_item else ""


class Timer(object):
    """Stands in for threading.Timer: records, fires on demand."""
    created = []

    def __init__(self, interval, function, args=()):
        self.interval, self.function, self.args = interval, function, args
        self.cancelled = False
        Timer.created.append(self)

    def start(self):
        pass

    def cancel(self):
        self.cancelled = True

    def fire(self):
        self.function(*self.args)


class HomeLayoutTest(KodiTestCase):
    WIDTHS = [131, 143, 172, 254, 142]

    def setUp(self):
        super(HomeLayoutTest, self).setUp()
        Timer.created = []
        self.measured = dict((sectionbar.MEASURE_ID + i, w) for i, w in enumerate(self.WIDTHS))
        kodi_window = mock.Mock()
        kodi_window.getControl = lambda cid: mock.Mock(getWidth=lambda: self.measured.get(cid, 0))
        for patch in (mock.patch.object(home.threading, "Timer", Timer),
                      mock.patch.object(home.xbmcgui, "Window", lambda win_id: kodi_window)):
            patch.start()
            self.addCleanup(patch.stop)

    def window(self):
        win = HomeWindow.__new__(HomeWindow)
        win._winID = 13000
        win._shuttingDown = False
        win.sectionList = [Item(label) for label in LABELS] + [Item("", is_item=False)] * 3
        win.controls = {}
        win.getControl = lambda control_id: win.controls.setdefault(control_id, mock.Mock())
        win.setProperty = mock.Mock()
        return win

    def theme(self, glide):
        config = dict(CONFIG, glide=glide)
        return mock.patch.object(util, "themeValue",
                                 lambda path, default=None: config if path == "home.section_bar" else default)

    def laid_out(self, win):
        with self.theme(True):
            win.layoutSectionBar()
            while Timer.created and not win.setProperty.called and len(Timer.created) < 10:
                Timer.created[-1].fire()
        return win

    def test_nothing_is_touched_in_themes_without_the_bar(self):
        win = self.window()
        with self.theme(False):
            win.layoutSectionBar()
        self.assertEqual({}, win.controls)
        self.assertEqual([], Timer.created)

    def test_the_layout_waits_for_kodi_to_size_the_labels(self):
        win = self.window()
        with self.theme(True):
            win.layoutSectionBar()
        self.assertEqual({}, win.controls)
        self.assertEqual(1, len(Timer.created))

    def test_a_second_change_replaces_the_pending_layout(self):
        win = self.window()
        with self.theme(True):
            win.layoutSectionBar()
            win.layoutSectionBar()
        self.assertEqual([True, False], [t.cancelled for t in Timer.created])

    def test_every_label_variant_is_placed_on_its_slot(self):
        win = self.laid_out(self.window())
        slots = sectionbar.layout(self.WIDTHS, CONFIG)
        for index, (x, width) in enumerate(slots):
            for first_id in sectionbar.LABEL_IDS:
                control = win.controls[first_id + index]
                control.setPosition.assert_called_once_with(x, 0)
                control.setWidth.assert_called_once_with(width)
        # the empty filler items of the list get no slot
        self.assertNotIn(sectionbar.LABEL_IDS[0] + len(LABELS), win.controls)

    def test_the_marker_parts_get_their_animations_and_the_bar_is_shown(self):
        win = self.laid_out(self.window())
        ids = sectionbar.MARKER_IDS
        for control_id in (ids["left"], ids["body"], ids["right"]) + tuple(ids["stretch"]):
            (animations,), _ = win.controls[control_id].setAnimations.call_args
            self.assertEqual(len(LABELS), len(animations), control_id)
        win.setProperty.assert_called_once_with("section.bar.ready", "1")

    def test_a_label_kodi_has_not_sized_yet_postpones_the_layout(self):
        del self.measured[sectionbar.MEASURE_ID + 3]
        win = self.window()
        with self.theme(True):
            win.layoutSectionBar()
            Timer.created[-1].fire()
            self.assertEqual({}, win.controls)
            self.assertEqual(2, len(Timer.created))
            self.measured[sectionbar.MEASURE_ID + 3] = 254
            Timer.created[-1].fire()
        win.setProperty.assert_called_once_with("section.bar.ready", "1")

    def test_a_template_without_the_controls_does_not_break_home(self):
        win = self.window()
        win.getControl = mock.Mock(side_effect=RuntimeError("no such control"))
        with self.theme(True), mock.patch.object(util, "ERROR"):
            win.layoutSectionBar()
            Timer.created[-1].fire()
