# coding=utf-8
"""
The search screen's link back to the home screen's sections - lib/windows/search.py.

A theme can show the home screen's sections on the search screen. The dialog publishes their titles in the
home screen's own order (so hidden and reordered libraries are respected), says which server is being
searched, and a click on one leaves the search for that section through the existing HOME:<key> command.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
from plexnet import plexapp  # noqa: E402
from lib.windows import windowutils  # noqa: E402
from lib.windows.search import SearchDialog  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class FakeSection(object):
    def __init__(self, key, title):
        self.key = key
        self.title = title


class FakeItem(object):
    def __init__(self, label, data_source, shown=True):
        self.label = label
        self.dataSource = data_source
        self._shown = shown

    def getProperty(self, name):
        return '1' if name == 'item' and self._shown else ''


class FakeHome(object):
    def __init__(self, items):
        self.sectionList = items


class FakeServer(object):
    name = "Den"


class FakeServerManager(object):
    def __init__(self, server):
        self.selectedServer = server


def searchDialog():
    """A SearchDialog without Kodi behind it that records its properties and commands."""
    dlg = SearchDialog.__new__(SearchDialog)
    dlg.properties = {}
    dlg.setProperty = lambda key, value: dlg.properties.__setitem__(key, value)
    dlg.commands = []
    dlg.goHome = lambda section=None, with_root=False: dlg.commands.append(section)
    dlg.isActive = True
    return dlg


class SectionBarTest(KodiTestCase):
    def setUp(self):
        super(SectionBarTest, self).setUp()
        self.movies = FakeSection("1", "Movies")
        self.shows = FakeSection("2", "TV Shows")
        self.home_section = FakeSection(None, "Home")
        home = FakeHome([
            FakeItem("Home", self.home_section),
            FakeItem("TV Shows", self.shows),
            FakeItem("Movies", self.movies),
            # the section list pads itself with empty items
            FakeItem("", None, shown=False),
            FakeItem("", FakeSection("9", ""), shown=False),
        ])
        for target, name, value in ((windowutils, "HOME", home),):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(plexapp, "SERVERMANAGER", FakeServerManager(FakeServer()))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.dlg = searchDialog()
        self.dlg.setupSectionBar()

    def test_titles_follow_the_home_screens_order(self):
        self.assertEqual(["Home", "TV Shows", "Movies"],
                         [self.dlg.properties["section.bar.{0}".format(i)] for i in range(3)])

    def test_unused_slots_are_cleared(self):
        for i in range(3, SearchDialog.SECTION_BAR_MAX):
            self.assertEqual("", self.dlg.properties["section.bar.{0}".format(i)])
        self.assertNotIn("section.bar.{0}".format(SearchDialog.SECTION_BAR_MAX), self.dlg.properties)

    def test_the_server_being_searched_is_named(self):
        self.assertEqual("Searching Den", self.dlg.properties["search.scope"])

    def test_without_a_server_nothing_is_claimed(self):
        with mock.patch.object(plexapp, "SERVERMANAGER", FakeServerManager(None)):
            self.dlg.setupSectionBar()
        self.assertEqual("", self.dlg.properties["search.scope"])

    def test_without_a_home_screen_the_bar_is_empty(self):
        with mock.patch.object(windowutils, "HOME", None):
            self.dlg.setupSectionBar()
        self.assertEqual("", self.dlg.properties["section.bar.0"])

    def test_a_click_goes_home_to_that_section(self):
        self.dlg.onClick(SearchDialog.SECTION_BAR_FIRST_ID + 2)
        self.assertEqual(["1"], self.dlg.commands)
        self.assertFalse(self.dlg.isActive)

    def test_the_home_button_goes_home_without_a_section(self):
        self.dlg.onClick(SearchDialog.SECTION_BAR_FIRST_ID)
        self.assertEqual([None], self.dlg.commands)

    def test_a_click_on_an_empty_slot_does_nothing(self):
        self.dlg.onClick(SearchDialog.SECTION_BAR_FIRST_ID + 7)
        self.assertEqual([], self.dlg.commands)
        self.assertTrue(self.dlg.isActive)

    def test_the_buttons_ids_clash_with_nothing_else_the_dialog_handles(self):
        ids = range(SearchDialog.SECTION_BAR_FIRST_ID, SearchDialog.SECTION_BAR_FIRST_ID + SearchDialog.SECTION_BAR_MAX)
        self.assertFalse(set(ids) & set(SearchDialog.SECTION_BUTTONS))
        self.assertFalse([i for i in ids if 1000 < i < 1037 or 2099 < i < 2200 or i in (951, 952, 953)])


class PinnedViewsTest(KodiTestCase):
    def test_a_view_sharing_its_librarys_key_is_not_offered(self):
        """Going home selects a section by key, so a pinned view could only ever lead to its library."""
        movies, pinned = FakeSection("1", "Movies"), FakeSection("1", "Movies: Collections")
        home = FakeHome([FakeItem("Home", FakeSection(None, "Home")), FakeItem("Movies", movies),
                         FakeItem("Movies: Collections", pinned), FakeItem("TV Shows", FakeSection("2", "TV Shows"))])
        with mock.patch.object(windowutils, "HOME", home), \
                mock.patch.object(plexapp, "SERVERMANAGER", FakeServerManager(FakeServer())):
            dlg = searchDialog()
            dlg.setupSectionBar()
        self.assertEqual(["Home", "Movies", "TV Shows"], [label for label, _ in dlg.barSections])
        self.assertEqual("", dlg.properties["section.bar.3"])
