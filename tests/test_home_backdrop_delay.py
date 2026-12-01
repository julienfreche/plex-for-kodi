# coding=utf-8
"""
The backdrop follows the focus only once it rests - lib/windows/home.py.

A theme can set home.backdrop_delay (ms). Without it the backdrop changes with every focus move, which loads a
screen-sized image and cross-fades two of them each time: expensive while a row is being scrolled through.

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
from lib.windows import home, kodigui  # noqa: E402
from lib.windows.home import HomeWindow  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class Timer(object):
    """Stands in for threading.Timer: records, fires on demand."""
    created = []

    def __init__(self, interval, function, args=()):
        self.interval, self.function, self.args = interval, function, args
        self.cancelled = self.started = False
        Timer.created.append(self)

    def start(self):
        self.started = True

    def cancel(self):
        self.cancelled = True

    def fire(self):
        if not self.cancelled:
            self.function(*self.args)


class BackdropDelayTest(KodiTestCase):
    def setUp(self):
        super(BackdropDelayTest, self).setUp()
        Timer.created = []
        self.win = HomeWindow.__new__(HomeWindow)
        self.win._shuttingDown = False
        self.win.updateFocusedItemInfo = mock.Mock()
        self.applied = []
        patches = [
            mock.patch.object(kodigui.BaseWindow, "updateBackgroundFrom",
                              lambda win, ds: self.applied.append(ds) or "url"),
            mock.patch.object(home.threading, "Timer", Timer),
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

    def test_without_a_delay_the_backdrop_changes_at_once(self):
        self.delay(0)
        self.assertEqual("url", self.win.updateBackgroundFrom("film"))
        self.assertEqual(["film"], self.applied)
        self.assertEqual([], Timer.created)

    def test_the_focused_items_texts_never_wait(self):
        self.delay(300)
        self.win.updateBackgroundFrom("film")
        self.win.updateFocusedItemInfo.assert_called_once_with("film")

    def test_with_a_delay_only_the_item_the_focus_rests_on_gets_its_backdrop(self):
        self.delay(300)
        for item in ("one", "two", "three"):
            self.assertTrue(self.win.updateBackgroundFrom(item))
        self.assertEqual([], self.applied)
        self.assertEqual([0.3, 0.3, 0.3], [t.interval for t in Timer.created])
        self.assertEqual([True, True, False], [t.cancelled for t in Timer.created])
        for timer in Timer.created:
            timer.fire()
        self.assertEqual(["three"], self.applied)

    def test_a_timer_that_fires_late_does_not_bring_an_old_backdrop_back(self):
        self.delay(300)
        self.win.updateBackgroundFrom("one")
        self.win.updateBackgroundFrom("two")
        Timer.created[0].cancelled = False  # it had already left the starting blocks
        Timer.created[0].fire()
        self.assertEqual([], self.applied)

    def test_nothing_is_set_while_home_shuts_down(self):
        self.delay(300)
        self.win.updateBackgroundFrom("film")
        self.win._shuttingDown = True
        Timer.created[0].fire()
        self.assertEqual([], self.applied)

    def test_no_item_no_timer(self):
        self.delay(300)
        self.win.updateBackgroundFrom(None)
        self.assertEqual([], Timer.created)
