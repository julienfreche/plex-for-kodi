# coding=utf-8
"""
The backdrop follows the focus only once it rests - lib/windows/kodigui.py, util.Debouncer.

A theme can set background.delay (ms). Without it the backdrop changes with every focus move, which loads a
screen-sized image and cross-fades two of them each time: expensive while a list is being scrolled through,
and at 4K (33 MB of GPU memory per backdrop) enough to run a 2 GB box out of memory in a long library.

See test_home_hubs for why abort_requested is set before the import. It also keeps the debouncers' threads
from doing anything here: what is pending is run with flush().
"""

from __future__ import absolute_import, unicode_literals

import gc
import weakref

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
from lib import util  # noqa: E402
from lib.windows import kodigui  # noqa: E402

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


class DebouncerKeepsNothingTest(KodiTestCase):
    """Its thread must not hold on to the arguments: a closed window it referred to stayed on screen."""

    def setUp(self):
        super(DebouncerKeepsNothingTest, self).setUp()
        self.seen = []
        self.debouncer = util.Debouncer(lambda window: self.seen.append(window.name), name="test")
        self.debouncer._start = lambda: None

    def test_a_step_runs_what_is_due_and_lets_go_of_it(self):
        class Thing(object):
            name = "window"

        thing = Thing()
        ref = weakref.ref(thing)
        self.debouncer.call(0, thing)
        del thing
        self.debouncer._step()
        gc.collect()
        self.assertEqual(["window"], self.seen)
        self.assertIsNone(ref())

    def test_a_step_leaves_what_is_not_due(self):
        self.debouncer._cond = mock.Mock(__enter__=mock.Mock(), __exit__=mock.Mock(return_value=False))
        self.debouncer.call(30, mock.Mock())
        self.debouncer._step()
        self.assertEqual([], self.seen)
        self.assertIsNotNone(self.debouncer._pending)

    def test_the_thread_only_steps(self):
        """Locals of the loop itself would outlive each call."""
        self.assertEqual(("self",), util.Debouncer._run.__code__.co_varnames)


class Window(object):
    """What updateBackgroundFrom needs of a window; the method itself is BaseWindow's."""
    width, height = 1920, 1080
    updateBackgroundFrom = kodigui.BaseWindow.__dict__["updateBackgroundFrom"]
    setBackgroundFromArt = kodigui.BaseWindow.__dict__["setBackgroundFromArt"]

    def __init__(self, applied):
        self._closing = False
        self.applied = applied

    def windowSetBackground(self, value):
        self.applied.append((self, value))
        return value


class BackdropDelayTest(KodiTestCase):
    def setUp(self):
        super(BackdropDelayTest, self).setUp()
        self.applied = []
        self.win = Window(self.applied)
        patches = [
            mock.patch.object(kodigui, "BACKDROP_DEBOUNCER", None),
            mock.patch.object(util, "backgroundFromArt", lambda art, width=0, height=0: art and "url:" + art),
            mock.patch.object(util.Debouncer, "_start", lambda debouncer: None),
            mock.patch.object(util.addonSettings, "dynamicBackgrounds", True, create=True),
        ]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def delay(self, ms):
        patch = mock.patch.object(util, "themeValue",
                                  lambda path, default=None: ms if path == "background.delay" else default)
        patch.start()
        self.addCleanup(patch.stop)

    def rest(self):
        """The focus rests: the delay passes."""
        kodigui.BACKDROP_DEBOUNCER.flush()

    def urls(self):
        return [url for _, url in self.applied]

    def test_without_a_delay_the_backdrop_changes_at_once(self):
        self.delay(0)
        self.assertEqual("url:/one", self.win.updateBackgroundFrom(film("one", art="/one")))
        self.assertEqual(["url:/one"], self.urls())
        self.assertIsNone(kodigui.BACKDROP_DEBOUNCER)

    def test_with_a_delay_only_the_item_the_focus_rests_on_gets_its_backdrop(self):
        self.delay(300)
        for name in ("one", "two", "three"):
            self.assertTrue(self.win.updateBackgroundFrom(film(name, art="/" + name)))
        self.assertEqual([], self.applied)
        self.rest()
        self.assertEqual(["url:/three"], self.urls())

    def test_an_item_without_artwork_is_not_reported_as_a_backdrop_to_come(self):
        # the hub code keeps looking for an item with artwork until this returns something
        self.delay(300)
        self.assertIsNone(self.win.updateBackgroundFrom(film("bare", art=None)))
        self.assertIsNone(kodigui.BACKDROP_DEBOUNCER)

    def test_parent_artwork_counts(self):
        self.delay(300)
        self.assertTrue(self.win.updateBackgroundFrom(Item(name="episode", grandparentArt="/show-art")))
        self.rest()
        self.assertEqual(["url:/show-art"], self.urls())

    def test_an_immediate_change_drops_the_one_that_was_waiting(self):
        self.delay(300)
        self.win.updateBackgroundFrom(film("one"))
        self.win.updateBackgroundFrom(film("bare", art=None))
        self.rest()
        self.assertEqual([None], self.urls())

    def test_a_window_that_closed_meanwhile_gets_nothing(self):
        self.delay(300)
        self.win.updateBackgroundFrom(film("one"))
        self.win._closing = True
        self.rest()
        self.assertEqual([], self.applied)

    def test_nothing_is_set_while_home_shuts_down(self):
        self.delay(300)
        self.win.updateBackgroundFrom(film("one"))
        self.win._shuttingDown = True
        self.rest()
        self.assertEqual([], self.applied)

    def test_only_the_window_the_focus_rested_in_last_gets_a_backdrop(self):
        # one waiting backdrop for the whole add-on: a library left for a detail screen does not load its own
        self.delay(300)
        other = Window(self.applied)
        self.win.updateBackgroundFrom(film("one", art="/one"))
        other.updateBackgroundFrom(film("two", art="/two"))
        self.rest()
        self.assertEqual([(other, "url:/two")], self.applied)

    def test_no_item_no_wait(self):
        self.delay(300)
        self.assertIsNone(self.win.updateBackgroundFrom(None))
        self.assertIsNone(kodigui.BACKDROP_DEBOUNCER)

    def test_backgrounds_switched_off_nothing_happens(self):
        self.delay(300)
        with mock.patch.object(util.addonSettings, "dynamicBackgrounds", False, create=True):
            self.assertIsNone(self.win.updateBackgroundFrom(film("one")))
        self.assertEqual([], self.applied)
        self.assertIsNone(kodigui.BACKDROP_DEBOUNCER)
