# coding=utf-8
"""
Back on the episodes page takes the window off the screen - lib/windows/episodes.py.

A controlled window's close() only ends its wait loop; the Kodi window goes when the object is released. If
anything still refers to it, it stays on screen with its closing flag set and swallows every Back. That is
what dismissOnClose is for, and the episodes page opts in - but it used to handle Back itself and return
before ControlledWindow could dismiss anything.
"""

from __future__ import absolute_import, unicode_literals

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
import xbmcgui  # noqa: E402

from lib.windows import episodes  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class Screen(episodes.EpisodesWindow):
    OPTIONS_GROUP_ID = 200

    def __init__(self):
        self.debouncing = False
        self.initialized = self.currentItemLoaded = True
        self.lastFocusID = self.lastNonOptionsFocusID = None
        self.closing = self._closing = False
        self.closed = 0

    def getFocusId(self):
        return 303

    def getProperty(self, key):
        return ''

    def doClose(self, **kw):
        if self.closing:
            return
        self.closing = True
        self.closed += 1


class EpisodesBackTest(KodiTestCase):
    def setUp(self):
        super(EpisodesBackTest, self).setUp()
        self.screen = Screen()
        patcher = mock.patch.object(xbmcgui.WindowXML, "close", create=True)
        self.dismiss = patcher.start()
        self.addCleanup(patcher.stop)
        patcher = mock.patch.object(xbmcgui.WindowXML, "onAction", create=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def press(self, action):
        self.screen.onAction(action)

    def test_the_page_opts_in(self):
        self.assertTrue(episodes.EpisodesWindow.dismissOnClose)

    def test_back_closes_and_dismisses(self):
        self.press(xbmcgui.ACTION_NAV_BACK)
        self.assertEqual(1, self.screen.closed)
        self.dismiss.assert_called_once_with(self.screen)

    def test_previous_menu_closes_and_dismisses(self):
        self.press(xbmcgui.ACTION_PREVIOUS_MENU)
        self.assertEqual(1, self.screen.closed)
        self.dismiss.assert_called_once_with(self.screen)

    def test_back_on_a_window_that_lingers_dismisses_it_again(self):
        """The state the box was found in: closing set, window still on screen."""
        self.screen.closing = True
        self.press(xbmcgui.ACTION_NAV_BACK)
        self.assertEqual(0, self.screen.closed)
        self.dismiss.assert_called_once_with(self.screen)

    def test_other_actions_do_not_close(self):
        self.press(xbmcgui.ACTION_MOVE_DOWN)
        self.assertEqual(0, self.screen.closed)
        self.dismiss.assert_not_called()
