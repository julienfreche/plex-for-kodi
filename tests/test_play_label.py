# coding=utf-8
"""
The labelled Play button says Resume for an item that was started - util.playLabel, lib/windows/episodes.py.

The movie page sets the window property play.label, the episodes page sets it on each episode's list item, so
the button follows the selection.
"""

from __future__ import absolute_import, unicode_literals

from types import SimpleNamespace

try:
    from unittest import mock
except ImportError:  # py2
    import mock

from kodienv import ENV

ENV.abort_requested = True
from lib import util  # noqa: E402
from lib.windows import episodes  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class Number(object):
    def __init__(self, value):
        self.value = value

    def asInt(self):
        return int(self.value)

    def asFloat(self):
        return float(self.value)


class ListItem(object):
    def __init__(self, offset):
        self.props = {}
        self.dataSource = SimpleNamespace(viewOffset=Number(offset), duration=Number(60000),
                                          _remainingTimeString=lambda offset: "1 min")

    def setProperty(self, key, value):
        self.props[key] = value


class PlayLabelTest(KodiTestCase):
    def test_an_item_that_was_not_started_plays(self):
        self.assertEqual("Play", util.playLabel(0))
        self.assertEqual("Play", util.playLabel(False))

    def test_an_item_in_progress_resumes(self):
        self.assertEqual("Resume", util.playLabel(1234))


class EpisodeProgressTest(KodiTestCase):
    def setUp(self):
        super(EpisodeProgressTest, self).setUp()
        self.screen = SimpleNamespace(width=1920, progressImageControl=mock.Mock())

    def progress(self, item, **kw):
        episodes.EpisodesWindow.setProgress(self.screen, item, **kw)
        return item.props["play.label"]

    def test_an_episode_in_progress_resumes(self):
        self.assertEqual("Resume", self.progress(ListItem(30000)))

    def test_an_episode_that_was_not_started_plays(self):
        self.assertEqual("Play", self.progress(ListItem(0)))

    def test_progress_reported_by_the_player_counts_before_the_server_has_it(self):
        self.assertEqual("Resume", self.progress(ListItem(0), view_offset=30000))

    def test_an_episode_played_to_the_end_plays_again(self):
        self.assertEqual("Play", self.progress(ListItem(30000), view_offset=0))
