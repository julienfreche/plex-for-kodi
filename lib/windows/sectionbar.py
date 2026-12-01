# coding=utf-8
"""
Layout of a section bar whose selection marker glides from one section to the next.

Kodi can lay out a row of labels of different widths by itself (a grouplist), but then nothing knows where
each label ended up, so a marker cannot follow the selection. Here the row is laid out in Python instead:
every label gets a slot, and the marker gets one conditional animation per slot. Kodi runs those animations
whenever the section list's selection changes, so the marker moves without any further Python involvement.

The marker is three images: two caps and a body. Only the body is stretched (zoom), which keeps the caps round.

Text widths are estimated from the advance widths of Noto Sans, the font Kodi's default skin (and therefore
this add-on) uses; the slot's padding absorbs the error.
"""
from __future__ import absolute_import, division

import unicodedata

# The controls a template has to provide. Labels: the first control of each of the three label variants (other,
# selected, focused), one control per section after it. Marker: the group of each cap, the group and the two
# images (unfocused, focused) of the body.
LABEL_IDS = (3700, 3720, 3740)
MAX_SECTIONS = 12
MARKER_IDS = {"left": 3781, "body": 3782, "stretch": (3783, 3784), "right": 3785}

# advance widths in 1/1000 em, Noto Sans Regular
_WIDTHS = dict(zip("abcdefghijklmnopqrstuvwxyz", (
    561, 615, 480, 615, 564, 344, 615, 618, 258, 258, 534, 258, 935,
    618, 605, 615, 615, 413, 479, 361, 618, 508, 786, 529, 510, 470)))
_WIDTHS.update(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", (
    639, 650, 632, 730, 556, 519, 728, 741, 339, 273, 619, 524, 907,
    760, 781, 605, 781, 622, 549, 556, 731, 600, 931, 586, 566, 572)))
_WIDTHS.update({c: 572 for c in "0123456789"})
_WIDTHS.update({" ": 260, ".": 268, ",": 268, ":": 268, "'": 225, "-": 322, "&": 732, "/": 372, "(": 300, ")": 300})
_DEFAULT_WIDTH = 600


def textWidth(text, em):
    """Estimated width in pixels of text set at a font size of em pixels."""
    total = 0
    for char in unicodedata.normalize("NFD", text):
        if unicodedata.combining(char):
            continue
        total += _WIDTHS.get(char, _DEFAULT_WIDTH)
    return total * em / 1000.0


def layout(labels, config):
    """
    [(x, width)] of each label's slot, the row centred in config["width"].

    config: em (font size in px), padding (each side of the text), gap (between slots), min and max (slot width),
    width (of the whole bar).
    """
    widths = []
    for label in labels:
        width = int(round(textWidth(label, config["em"]) + 2 * config["padding"]))
        widths.append(max(config["min"], min(config["max"], width)))

    total = sum(widths) + config["gap"] * max(0, len(widths) - 1)
    x = int(round((config["width"] - total) / 2.0))
    slots = []
    for width in widths:
        slots.append((x, width))
        x += width + config["gap"]
    return slots


def markerAnimations(slots, cap, body, condition, time=200):
    """
    The animations that put a three-part marker on each slot: {"left": [...], "body": [...], "stretch": [...],
    "right": [...]}, each a list of (event, attributes) for Control.setAnimations().

    The parts are expected at x = 0 (left cap), cap (body, `body` wide) and cap + body (right cap), with the body
    image inside a group of its own: the group slides ("body") and the image is stretched ("stretch") around its
    left edge. Kodi takes the centre of a zoom set from Python relative to the control's parent, so that edge is
    at 0. condition is a Kodi boolean with {0} for the 1-based slot number.
    """
    tween = "time={0} tween=sine easing=inout".format(time)
    out = {"left": [], "body": [], "stretch": [], "right": []}
    for number, (x, width) in enumerate(slots, 1):
        when = "condition=" + condition.format(number)
        slide = "effect=slide end={0},0 {1} {2}".format(x, tween, when)
        out["left"].append(("conditional", slide))
        out["body"].append(("conditional", slide))
        scale = 100.0 * (width - 2 * cap) / body
        out["stretch"].append(("conditional", "effect=zoom end={0:.3f},100 center=0,0 {1} {2}".format(
            scale, tween, when)))
        out["right"].append(("conditional", "effect=slide end={0},0 {1} {2}".format(
            x + width - 2 * cap - body, tween, when)))
    return out
