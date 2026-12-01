# coding=utf-8
"""
The backdrop follows the focus only once it rests - lib/windows/home.py, util.Debouncer.

A theme can set home.backdrop_delay (ms). Without it the backdrop changes with every focus move, which loads a
screen-sized image and cross-fades two of them each time: expensive while a row is being scrolled through.

See test_home_hubs for why abort_requested is set before the import. It also keeps the debouncers' threads
from doing anything here: what is pending is run with flush().
"""

from __future__ import absolute_import, unicode_literals

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
from lib import util  # noqa: E402
from lib.windows import kodigui  # noqa: E402
from lib.windows.home import HomeWindow  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class Item(dict):
    """A hub item as far as backdrops go: get() like a PlexObject."""


def film(name, art="/art"):
    return Item(name=name, art=art) if art else Item(name=name)


class DebouncerTest(KodiTestCase):
    def setUp(self):
        super(DebouncerTest, self).setUp()
        self.calls = []
        self.debouncer = util.Debouncer(lambda *args: self.calls.append(args), name="test")
        self.debouncer._start = lambda: None  # no thread: flush() runs what is pending

    def test_only_the_latest_call_runs(self):
        for value in (1, 2, 3):
            self.debouncer.call(0.3, value)
        self.debouncer.flush()
        self.assertEqual([(3,)], self.calls)

    def test_nothing_pending_nothing_runs(self):
        self.debouncer.flush()
        self.assertEqual([], self.calls)

    def test_a_cancelled_call_does_not_run(self):
        self.debouncer.call(0.3, 1)
        self.debouncer.cancel()
        self.debouncer.flush()
        self.assertEqual([], self.calls)

    def test_it_runs_once(self):
        self.debouncer.call(0.3, 1)
        self.debouncer.flush()
        self.debouncer.flush()
        self.assertEqual([(1,)], self.calls)


class BackdropDelayTest(KodiTestCase):
    def setUp(self):
        super(BackdropDelayTest, self).setUp()
        self.win = HomeWindow.__new__(HomeWindow)
        self.win._shuttingDown = False
        self.applied = []
        patches = [
            mock.patch.object(kodigui.BaseWindow, "updateBackgroundFrom",
                              lambda win, ds: self.applied.append(ds) or "url"),
            mock.patch.object(util.Debouncer, "_start", lambda debouncer: None),
            mock.patch.object(util.addonSettings, "dynamicBackgrounds", True, create=True),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def delay(self, ms):
        patch = mock.patch.object(util, "themeValue",
                                  lambda path, default=None: ms if path == "home.backdrop_delay" else default)
        patch.start()
        self.addCleanup(patch.stop)

    def rest(self):
        """The focus rests: the delay passes."""
        self.win._backdropDebouncer.flush()

    def test_without_a_delay_the_backdrop_changes_at_once(self):
        self.delay(0)
        item = film("one")
        self.assertEqual("url", self.win.updateBackgroundFrom(item))
        self.assertEqual([item], self.applied)
        self.assertFalse(hasattr(self.win, "_backdropDebouncer"))

    def test_with_a_delay_only_the_item_the_focus_rests_on_gets_its_backdrop(self):
        self.delay(300)
        items = [film("one"), film("two"), film("three")]
        for item in items:
            self.assertTrue(self.win.updateBackgroundFrom(item))
        self.assertEqual([], self.applied)
        self.rest()
        self.assertEqual([items[-1]], self.applied)

    def test_an_item_without_artwork_is_not_reported_as_a_backdrop_to_come(self):
        # the hub code keeps looking for an item with artwork until this returns something
        self.delay(300)
        bare = film("bare", art=None)
        with mock.patch.object(kodigui.BaseWindow, "updateBackgroundFrom", lambda win, ds: None):
            self.assertIsNone(self.win.updateBackgroundFrom(bare))
        self.assertFalse(hasattr(self.win, "_backdropDebouncer"))

    def test_parent_artwork_counts(self):
        self.delay(300)
        self.assertTrue(self.win.updateBackgroundFrom(Item(name="episode", grandparentArt="/show-art")))
        self.rest()
        self.assertEqual(1, len(self.applied))

    def test_an_immediate_change_drops_the_one_that_was_waiting(self):
        self.delay(300)
        self.win.updateBackgroundFrom(film("one"))
        bare = film("bare", art=None)
        self.win.updateBackgroundFrom(bare)
        self.rest()
        self.assertEqual([bare], self.applied)

    def test_nothing_is_set_while_home_shuts_down(self):
        self.delay(300)
        self.win.updateBackgroundFrom(film("one"))
        self.win._shuttingDown = True
        self.rest()
        self.assertEqual([], self.applied)

    def test_no_item_no_wait(self):
        self.delay(300)
        self.win.updateBackgroundFrom(None)
        self.assertFalse(hasattr(self.win, "_backdropDebouncer"))
