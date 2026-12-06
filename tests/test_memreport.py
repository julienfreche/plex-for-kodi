# coding=utf-8
"""lib/memreport.py: counts the add-on's live objects per class."""
from __future__ import absolute_import, unicode_literals

from kodienv import ENV

ENV.abort_requested = True
from lib import memreport  # noqa: E402

from .base import KodiTestCase  # noqa: E402


def make(module, name):
    return type(str(name), (object,), {"__module__": module})


class MemReportTest(KodiTestCase):
    def test_only_the_addons_classes_are_counted(self):
        Window = make("lib.windows.seekdialog", "SeekDialog")
        Other = make("somewhere.else", "Thing")
        objects = [Window(), Window(), Other(), 3, "text"]
        self.assertEqual({"lib.windows.seekdialog.SeekDialog": 2}, dict(memreport.counts(objects)))

    def test_the_report_is_one_line_with_the_totals(self):
        line = memreport.report()
        self.assertTrue(line.startswith("memreport: objects="))
        self.assertNotIn("\\n", line)
        self.assertIn(" addon=", line)
