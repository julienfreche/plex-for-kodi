# coding=utf-8
"""
The focused hub item on Home - lib/windows/home.py.

Home publishes the item under the focus as window properties (focused.title, .subtitle, .meta, .summary and
.logo) for themes that describe it outside of its hub. The texts are composed here rather than in the skin
because they depend on the item's type and on how far it has been watched; the logo is resolved off the UI
thread because the first look at one asks the server.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
from lib import backgroundthread, util  # noqa: E402
from lib.windows.home import FocusedItemLogoTask, HomeWindow  # noqa: E402

from .base import KodiTestCase  # noqa: E402

BULLET = u" • "
MINUTE = 60 * 1000


class Value(object):
    """Stands in for a PlexValue: truthy when set, with asInt()."""

    def __init__(self, value):
        self.value = value

    def asInt(self):
        return int(self.value)

    def __bool__(self):
        return bool(self.value)

    __nonzero__ = __bool__

    def __str__(self):
        return str(self.value)

    def __format__(self, spec):
        return format(str(self.value), spec)


class FakeItem(object):
    def __init__(self, type, **attrs):
        self.type = type
        self._attrs = attrs
        for name, value in attrs.items():
            setattr(self, name, value)

    def get(self, name, default=None):
        value = self._attrs.get(name, default)
        if name in ("duration", "viewOffset") and value is not None:
            return Value(value)
        return value

    def __getattr__(self, name):
        # attributes the server didn't send read as empty, as on a PlexObject
        return ""


def homeWindow():
    """A HomeWindow without Kodi behind it that records the properties it sets."""
    win = HomeWindow.__new__(HomeWindow)
    win.properties = {}
    win.setProperty = lambda key, value: win.properties.__setitem__(key, value)
    win.setProperties = lambda keys, values: win.properties.update(zip(keys, values))
    win._focusedLogos = {}
    win._focusedLogoKey = None
    win._focusedLogoTask = None
    return win


def theme_shows_it(shown=True):
    """home.focused_item: the properties are only published for themes that show them."""
    return mock.patch.object(util, "themeValue",
                             lambda path, default=None: shown if path == "home.focused_item" else default)


class FocusedItemTextTest(KodiTestCase):
    def setUp(self):
        super(FocusedItemTextTest, self).setUp()
        patch = theme_shows_it()
        patch.start()
        self.addCleanup(patch.stop)
        self.win = homeWindow()
        # the logo has its own tests below
        self.win.updateFocusedItemLogo = lambda ds: None

    def describe(self, item):
        self.win.updateFocusedItemInfo(item)
        return self.win.properties

    def test_a_film_shows_its_title_year_length_and_rating(self):
        props = self.describe(FakeItem("movie", title="The Martian", year=2015, duration=144 * MINUTE,
                                       contentRating="PG-13", summary="  Stranded on Mars.  "))
        self.assertEqual("The Martian", props["focused.title"])
        self.assertEqual("", props["focused.subtitle"])
        self.assertEqual(["2015", "2:24 h", "PG-13"], props["focused.meta"].split(BULLET))
        self.assertEqual("Stranded on Mars.", props["focused.summary"])

    def test_an_episode_is_titled_by_its_show(self):
        props = self.describe(FakeItem("episode", title="Oceans Three", grandparentTitle="Futurama", parentIndex=11,
                                       index=8, year=2026, duration=22 * MINUTE, contentRating="TV-14"))
        self.assertEqual("Futurama", props["focused.title"])
        self.assertEqual(["S11", "E8", "Oceans Three"], props["focused.subtitle"].split(BULLET))
        # an episode's year says little next to its season and number
        self.assertEqual(["22 m", "TV-14"], props["focused.meta"].split(BULLET))

    def test_an_episode_without_a_number_keeps_only_its_title(self):
        props = self.describe(FakeItem("episode", title="Special", grandparentTitle="Futurama"))
        self.assertEqual("Special", props["focused.subtitle"])

    def test_a_season_is_titled_by_its_show(self):
        props = self.describe(FakeItem("season", title="Season 3", parentTitle="Andor"))
        self.assertEqual(("Andor", "Season 3"), (props["focused.title"], props["focused.subtitle"]))

    def test_an_item_in_progress_shows_what_is_left(self):
        props = self.describe(FakeItem("movie", title="Jumpers", duration=100 * MINUTE, viewOffset=40 * MINUTE))
        self.assertEqual("1 h left", props["focused.meta"])

    def test_an_unstarted_item_shows_its_full_length(self):
        props = self.describe(FakeItem("movie", title="Jumpers", duration=100 * MINUTE, viewOffset=0))
        self.assertEqual("1:40 h", props["focused.meta"])

    def test_an_offset_past_the_end_is_not_shown_as_negative_time(self):
        props = self.describe(FakeItem("movie", title="Jumpers", duration=100 * MINUTE, viewOffset=101 * MINUTE))
        self.assertEqual("1:40 h", props["focused.meta"])

    def test_an_item_with_nothing_but_a_title_still_clears_the_rest(self):
        props = self.describe(FakeItem("artist", title="Air"))
        self.assertEqual(("Air", "", "", ""), (props["focused.title"], props["focused.subtitle"],
                                               props["focused.meta"], props["focused.summary"]))

    def test_no_item_changes_nothing(self):
        self.win.properties["focused.title"] = "before"
        self.win.updateFocusedItemInfo(None)
        self.assertEqual({"focused.title": "before"}, self.win.properties)


class FocusedItemGateTest(KodiTestCase):
    def test_a_theme_that_does_not_show_it_pays_nothing(self):
        win = homeWindow()
        win.updateFocusedItemLogo = mock.Mock()
        with theme_shows_it(False):
            win.updateFocusedItemInfo(FakeItem("movie", title="The Martian"))
        self.assertEqual({}, win.properties)
        win.updateFocusedItemLogo.assert_not_called()

    def test_getting_the_focus_describes_the_item_and_moves_the_backdrop(self):
        win = homeWindow()
        win.updateFocusedItemInfo = mock.Mock()
        win.updateBackgroundFrom = mock.Mock(return_value="url")
        self.assertEqual("url", win.focusedItemChanged("item"))
        win.updateFocusedItemInfo.assert_called_once_with("item")
        win.updateBackgroundFrom.assert_called_once_with("item")

    def test_filling_a_hub_does_not_describe_its_items(self):
        # showHubs sets the backdrop from the first item with artwork of the hubs it fills; that is not a focus
        # change, and used to overwrite the focused item's texts
        import inspect
        source = inspect.getsource(HomeWindow.updateBackgroundFrom)
        self.assertNotIn("updateFocusedItemInfo", source)

    def test_items_without_a_key_do_not_share_a_logo(self):
        one, two = FakeItem("clip", title="One"), FakeItem("clip", title="Two")
        self.assertNotEqual(HomeWindow.focusedLogoKey(one), HomeWindow.focusedLogoKey(two))
        self.assertEqual("12", HomeWindow.focusedLogoKey(FakeItem("movie", ratingKey="12")))


class FocusedItemLogoTest(KodiTestCase):
    def setUp(self):
        super(FocusedItemLogoTest, self).setUp()
        self.win = homeWindow()
        self.queued = []
        patcher = mock.patch.object(backgroundthread.BGThreader, "addTasksToFront",
                                    side_effect=lambda tasks: self.queued.extend(tasks))
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_new_item_clears_the_logo_and_resolves_it_in_the_background(self):
        self.win.properties["focused.logo"] = "http://server/previous.png"
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="1"))
        self.assertEqual("", self.win.properties["focused.logo"])
        self.assertEqual(1, len(self.queued))
        self.assertIsInstance(self.queued[0], FocusedItemLogoTask)

    def test_the_task_asks_for_the_heros_box_and_ratio(self):
        item = FakeItem("movie", ratingKey="1")
        self.win.updateFocusedItemLogo(item)
        with mock.patch.object(util, "clearLogoFrom", return_value="http://server/logo.png") as clearLogoFrom:
            self.queued[0].run()
        width, height = HomeWindow.FOCUSED_LOGO_DIM
        clearLogoFrom.assert_called_once_with(item, width, height, min_ratio=HomeWindow.FOCUSED_LOGO_MIN_RATIO)
        self.assertEqual("http://server/logo.png", self.win.properties["focused.logo"])

    def test_a_logo_seen_before_is_set_at_once(self):
        self.win.focusedItemLogoCallback(FakeItem("movie", ratingKey="1"), "http://server/logo.png")
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="1"))
        self.assertEqual("http://server/logo.png", self.win.properties["focused.logo"])
        self.assertEqual([], self.queued)

    def test_an_item_known_to_have_no_logo_is_not_asked_about_again(self):
        self.win.focusedItemLogoCallback(FakeItem("movie", ratingKey="1"), "")
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="1"))
        self.assertEqual("", self.win.properties["focused.logo"])
        self.assertEqual([], self.queued)

    def test_moving_on_cancels_the_pending_lookup(self):
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="1"))
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="2"))
        self.assertTrue(self.queued[0].isCanceled())
        self.assertFalse(self.queued[1]._canceled)

    def test_a_canceled_task_neither_asks_nor_reports(self):
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="1"))
        task = self.queued[0]
        task.cancel()
        with mock.patch.object(util, "clearLogoFrom") as clearLogoFrom:
            task.run()
        clearLogoFrom.assert_not_called()
        self.assertEqual({}, self.win._focusedLogos)

    def test_a_late_answer_for_another_item_is_remembered_but_not_shown(self):
        self.win.updateFocusedItemLogo(FakeItem("movie", ratingKey="2"))
        self.win.focusedItemLogoCallback(FakeItem("movie", ratingKey="1"), "http://server/one.png")
        self.assertEqual("", self.win.properties["focused.logo"])
        self.assertEqual("http://server/one.png", self.win._focusedLogos["1"])


class ListItem(object):
    def __init__(self, source, end=False):
        self.dataSource = source
        self.end = end

    def getProperty(self, key):
        return "1" if key == "is.end" and self.end else ""


class Hub(object):
    def __init__(self, selected):
        self.selected = selected

    def getSelectedItem(self):
        return self.selected


class RefilledHubTest(KodiTestCase):
    """
    A hub filled again under the focus - found on the box after finishing a film from Continue Watching: the
    film left the hub, the focus was on the next item, the texts still described the film and the backdrop was
    the first item of another hub.
    """

    def window(self, focus, *hubs):
        win = homeWindow()
        win.hubControls = hubs
        win.lastFocusID = focus
        win.focusedItemChanged = mock.Mock()
        return win

    def test_the_item_now_under_the_focus_is_described_and_gets_the_backdrop(self):
        win = self.window(400, Hub(ListItem("simpsons")), Hub(ListItem("mean girls")))
        with theme_shows_it():
            win.syncFocusedItem()
        win.focusedItemChanged.assert_called_once_with("simpsons")

    def test_it_is_the_focused_hub_that_counts(self):
        win = self.window(401, Hub(ListItem("simpsons")), Hub(ListItem("mean girls")))
        with theme_shows_it():
            win.syncFocusedItem()
        win.focusedItemChanged.assert_called_once_with("mean girls")

    def test_nothing_changes_while_the_focus_is_elsewhere(self):
        for focus in (None, 101, 399, 402):
            win = self.window(focus, Hub(ListItem("simpsons")), Hub(ListItem("mean girls")))
            with theme_shows_it():
                win.syncFocusedItem()
            win.focusedItemChanged.assert_not_called()

    def test_an_empty_hub_or_its_more_item_describes_nothing(self):
        for selected in (None, ListItem(None), ListItem("more", end=True)):
            win = self.window(400, Hub(selected))
            with theme_shows_it():
                win.syncFocusedItem()
            win.focusedItemChanged.assert_not_called()

    def test_themes_that_do_not_describe_the_item_keep_their_behaviour(self):
        win = self.window(400, Hub(ListItem("simpsons")))
        with theme_shows_it(False):
            win.syncFocusedItem()
        win.focusedItemChanged.assert_not_called()

    def test_before_the_hubs_exist_nothing_happens(self):
        win = self.window(400)
        win.hubControls = None
        with theme_shows_it():
            win.syncFocusedItem()
        win.focusedItemChanged.assert_not_called()

    def test_every_hub_fill_ends_with_it(self):
        import inspect
        source = inspect.getsource(HomeWindow.showHub) if hasattr(HomeWindow, "showHub") else ""
        self.assertIn("self._showHub(", source)
        self.assertLess(source.index("self._showHub("), source.index("self.syncFocusedItem()"))
