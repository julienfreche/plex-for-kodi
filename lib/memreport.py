# coding=utf-8
"""
Which of the add-on's objects are alive, for finding what a playback leaves behind.

Asked for from outside the add-on, in the add-on's own interpreter:
    kodi-send -a 'NotifyAll(pm4k, memreport)'      (or JSONRPC.NotifyAll sender pm4k, message memreport)
It writes one line to kodi.log: the number of tracked objects, then the add-on's classes with live instances,
most first. Run it after each playback: a class whose count only grows is being kept alive.
"""
from __future__ import absolute_import

import gc
import sys
from collections import Counter

PREFIXES = ("lib.", "plexnet.")


def counts(objects=None):
    """Live instances per add-on class: {'lib.windows.seekdialog.SeekDialog': 1, ...}."""
    found = Counter()
    for obj in gc.get_objects() if objects is None else objects:
        cls = getattr(obj, "__class__", None)
        module = getattr(cls, "__module__", None)
        if isinstance(module, str) and module.startswith(PREFIXES):
            found["{0}.{1}".format(module, cls.__name__)] += 1
    return found


def report(limit=25):
    gc.collect()
    objects = gc.get_objects()
    found = counts(objects)
    blocks = getattr(sys, "getallocatedblocks", lambda: -1)()
    top = ", ".join("{0}={1}".format(name.split(".")[-1], n) for name, n in found.most_common(limit))
    return "memreport: objects={0} blocks={1} addon={2} | {3}".format(len(objects), blocks, sum(found.values()), top)
