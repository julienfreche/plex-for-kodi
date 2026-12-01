# coding=utf-8
"""
The refresh button of Home's top bar - lib/windows/home.py.

A theme can show a button left of the server name (theme value home.refresh_button.show) that reloads the
libraries and their hubs from the server. It stays on the library that was selected, which the reload itself
does not handle: Home's own hubs arrive last and used to be drawn over the library's.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

import threading

try:
    from unittest import mock
except ImportError:  # py2
    import mock

import xbmcgui
from kodienv import ENV

ENV.abort_requested = True
from lib import util  # noqa: E402
from lib.windows import home  # noqa: E402
from lib.windows.home import HomeWindow  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class Section(object):
    def __init__(self, key, title="Section"):
        self.key = key
        self.title = title


class Hubs(list):
    lastUpdated = 0
    invalid = False
    identifier = None


def make_window(last_section=None):
    win = HomeWindow.__new__(HomeWindow)
    win.lock = threading.RLock()
    win.sectionHubs = {}
    win.lastSection = last_section
    win.setBoolProperty = mock.Mock()
    win.showHubs = mock.Mock()
    win.sortHubsByUserOrder = lambda hubs, **kwargs: hubs
    win.hasCrossSectionHubs = lambda key: False
    win.setFocusId = mock.Mock()
    return win


def with_button(shown):
    return mock.patch.object(util, "themeValue",
                             lambda path, default=None: shown if path == "home.refresh_button.show" else default)


class FirstServerBarButtonTest(KodiTestCase):
    def test_it_is_the_server_button_in_themes_without_a_refresh_button(self):
        with with_button(False):
            self.assertEqual(HomeWindow.SERVER_BUTTON_ID, make_window().firstServerBarButtonID)

    def test_it_is_the_refresh_button_where_the_theme_shows_one(self):
        with with_button(True):
            self.assertEqual(HomeWindow.REFRESH_BUTTON_ID, make_window().firstServerBarButtonID)


class RefreshButtonClickTest(KodiTestCase):
    def test_a_click_reloads_and_stays_on_the_selected_library(self):
        movies = Section("1", "Movies")
        win = make_window(last_section=movies)
        win.serverRefresh = mock.Mock(return_value=True)
        win._ignoreInput = False
        win.onClick(HomeWindow.REFRESH_BUTTON_ID)
        win.serverRefresh.assert_called_once_with(section=movies)
        # the reload moves the focus to the section list; it comes back to the button
        win.setFocusId.assert_called_once_with(HomeWindow.REFRESH_BUTTON_ID)

    def test_the_focus_is_left_alone_when_there_is_no_server(self):
        win = make_window(last_section=Section(None))
        win.serverRefresh = mock.Mock(return_value=False)
        win.refreshButtonClicked()
        win.setFocusId.assert_not_called()


class HomeHubsWhileALibraryIsSelectedTest(KodiTestCase):
    def test_homes_hubs_are_stored_but_not_drawn_over_a_library(self):
        win = make_window(last_section=Section("1", "Movies"))
        home_section = Section(None, "Home")
        hubs = Hubs(["continue"])
        win.sectionHubsCallback(home_section, hubs)
        self.assertEqual(["continue"], list(win.sectionHubs[None]))
        win.showHubs.assert_not_called()

    def test_homes_hubs_are_drawn_when_home_is_selected(self):
        home_section = Section(None, "Home")
        win = make_window(last_section=home_section)
        win.sectionHubsCallback(home_section, Hubs(["continue"]))
        win.showHubs.assert_called_once()

    def test_the_selected_librarys_hubs_are_drawn_when_they_arrive(self):
        movies = Section("1", "Movies")
        win = make_window(last_section=movies)
        win._pendingLibrarySections = 0
        win.sectionHubsCallback(movies, Hubs(["recent"]))
        win.showHubs.assert_called_once()
