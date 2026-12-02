# coding=utf-8
"""
The player's OSD on pause - lib/windows/seekdialog.py, setting osd_on_pause.

With the setting on, pausing shows the OSD at once and keeps it for PAUSE_OSD_HIDE_DELAY seconds; going on
playing takes an OSD that only came up for the pause away again. A pause the player makes for itself (around a
seek) shows nothing, and without the setting nothing changes.

See test_home_hubs for why abort_requested is set before the import.
"""

from __future__ import absolute_import, unicode_literals

import time

from kodienv import ENV

ENV.abort_requested = True
from lib.windows.seekdialog import SeekDialog  # noqa: E402

from .base import KodiTestCase  # noqa: E402


class Handler(object):
    pausedForSeek = False
    seekBackTo = None
    seekBackToDone = False


def seekDialog(osd_on_pause=True, hide_delay=4):
    """A SeekDialog without Kodi or a player behind it that records what happens to its OSD."""
    dlg = SeekDialog.__new__(SeekDialog)
    dlg.osdOnPause = osd_on_pause
    dlg._osdShownForPause = False
    dlg._hideDelay = hide_delay
    dlg.initialized = True
    dlg.hasDialog = False
    dlg._playlistDialogVisible = False
    dlg.handler = Handler()
    dlg.timeout = None
    dlg.visible = False
    dlg.shown = []
    dlg.osdVisible = lambda: dlg.visible

    def show(focusButton=True):
        dlg.visible = True
        dlg.shown.append(focusButton)
    dlg.showOSD = show
    # what the pause and resume callbacks touch besides the OSD
    dlg.useAlternateSeek = False
    dlg.videoPausedForAudioStreamChange = False
    dlg.resumeSeekBehind = dlg.resumeSeekBehindPause = dlg.resumeSeekBehindAfter = 0
    dlg._ignoreInput = False
    dlg.ldTimer = None
    dlg.idleTime = dlg.pausedAt = None
    return dlg


class OSDOnPauseTest(KodiTestCase):
    def test_pausing_shows_the_osd_for_ten_seconds(self):
        dlg = seekDialog()
        before = time.time()
        dlg.onPlayBackPaused()
        self.assertEqual([True], dlg.shown)
        self.assertGreaterEqual(dlg.timeout, before + SeekDialog.PAUSE_OSD_HIDE_DELAY)
        self.assertLess(dlg.timeout, time.time() + SeekDialog.PAUSE_OSD_HIDE_DELAY + 1)

    def test_a_longer_configured_hide_delay_wins(self):
        dlg = seekDialog(hide_delay=30)
        dlg.onPlayBackPaused()
        self.assertGreaterEqual(dlg.timeout, time.time() + 29)

    def test_without_the_setting_nothing_changes(self):
        dlg = seekDialog(osd_on_pause=False)
        dlg.onPlayBackPaused()
        self.assertEqual([], dlg.shown)
        self.assertIsNone(dlg.timeout)

    def test_an_osd_that_is_already_up_stays_and_gets_the_longer_time(self):
        dlg = seekDialog()
        dlg.visible = True
        dlg.onPlayBackPaused()
        self.assertEqual([], dlg.shown)
        self.assertGreaterEqual(dlg.timeout, time.time() + SeekDialog.PAUSE_OSD_HIDE_DELAY - 1)
        # ... and it was not brought up by the pause, so resuming leaves it alone
        dlg.timeout = marker = time.time() + 100
        dlg.onPlayBackResumed()
        self.assertEqual(marker, dlg.timeout)

    def test_the_players_own_pause_around_a_seek_shows_nothing(self):
        dlg = seekDialog()
        dlg.handler.pausedForSeek = True
        dlg.onPlayBackPaused()
        self.assertEqual([], dlg.shown)

    def test_nothing_is_shown_before_the_dialog_is_ready_or_under_another_dialog(self):
        for attr, value in (("initialized", False), ("hasDialog", True), ("_playlistDialogVisible", True)):
            dlg = seekDialog()
            setattr(dlg, attr, value)
            dlg.onPlayBackPaused()
            self.assertEqual([], dlg.shown, attr)

    def test_resuming_hides_the_osd_that_came_up_for_the_pause(self):
        dlg = seekDialog()
        dlg.onPlayBackPaused()
        dlg.onPlayBackResumed()
        self.assertLessEqual(dlg.timeout, time.time() + 0.5)
        self.assertFalse(dlg._osdShownForPause)

    def test_an_osd_hidden_meanwhile_is_forgotten(self):
        dlg = seekDialog()
        dlg.onPlayBackPaused()
        dlg.visible = False          # the ten seconds passed, or the user closed it
        dlg.timeout = marker = time.time() + 100
        dlg.onPlayBackResumed()
        self.assertEqual(marker, dlg.timeout)
