# coding=utf-8
"""
Layout of a section bar whose selection marker glides from one section to the next.

Kodi can lay out a row of labels of different widths by itself (a grouplist), but then nothing knows where
each label ended up, so a marker cannot follow the selection. Here the row is laid out in Python instead:
every label gets a slot, and the marker gets one conditional animation per slot. Kodi runs those animations
whenever the section list's selection changes, so the marker moves without any further Python involvement.

The width of each slot is not guessed: the template carries one invisible, auto-sized label per section, and
Kodi reports the width it gave it. That keeps the bar right under any skin font.

The marker is drawn twice. While the bar has the focus it is opaque and glides, and it is built from pieces
that only ever slide: two round caps and, between them, a few overlapping flat blocks spread evenly. Slides of different conditions add up, so halfway between two sections
the pieces are exactly halfway too. A stretched (zoomed) middle cannot do that: zooms multiply, and between a
slot narrower and one wider than the middle's own width a gap opens next to the cap for a few frames.

While the focus is elsewhere the marker is translucent, where overlapping pieces would show. That one is two
caps and a stretched middle, and it jumps instead of gliding (time 0), which the zoom does correctly.

A row wider than the bar is slid as a whole, by the same kind of animation, so the selected section stays in
view.
"""
from __future__ import absolute_import, division

# The controls a template has to provide, each kind numbered from its first id, one per section.
# Measure: invisible auto-sized labels. Labels: the three variants of a section's label (other, selected,
# focused). Strip: the group holding labels and marker, which is slid when the row is wider than the bar.
# Marker: of the unfocused one, the group of each cap, and the group and the image of the body; of the focused
# one, its two caps and its flat pieces, numbered from PIECE_ID.
MAX_SECTIONS = 30  # room in the id ranges; a theme draws home.section_bar.max_sections of them
LABEL_IDS = (3700, 3730, 3760)
MEASURE_ID = 3790
STRIP_ID = 3680
MARKER_IDS = {"left": 3681, "body": 3682, "stretch": (3683,), "right": 3685}
FOCUSED_CAP_IDS = {"left": 3686, "right": 3687}
PIECE_ID = 3688
MAX_PIECES = 12  # up to the first label id


def layout(widths, config):
    """
    ([(x, width)], [offset]): each section's slot from the measured width of its label, and how far the whole
    row has to be slid while that section is selected.

    A row that fits config["width"] is centred and never slides. A wider one starts at the bar's left edge and
    is slid to keep the selected section in the middle, without ever leaving a gap at either end.
    """
    widths = [int(round(width)) for width in widths]
    total = sum(widths) + config["gap"] * max(0, len(widths) - 1)
    fits = total <= config["width"]
    x = int(round((config["width"] - total) / 2.0)) if fits else 0
    slots, offsets = [], []
    for width in widths:
        slots.append((x, width))
        if fits:
            offsets.append(0)
        else:
            centred = int(round(config["width"] / 2.0 - (x + width / 2.0)))
            offsets.append(max(config["width"] - total, min(0, centred)))
        x += width + config["gap"]
    return slots, offsets


def stripAnimations(offsets, condition, time=200):
    """The slides that keep the selected section in view: one per section whose offset is not 0."""
    return [("conditional", "effect=slide end={0},0 time={1} tween=sine easing=inout condition={2}".format(
        offset, time, condition.format(number))) for number, offset in enumerate(offsets, 1) if offset]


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


def pieceAnimations(slots, cap, count, flat, condition, time=200):
    """
    The animations of a marker made of two round caps and `count` flat pieces, each `flat` wide, that only
    slide: {"left": [...], "right": [...], "flats": [[...] per piece]}, each a list of (event, attributes) for
    Control.setAnimations().

    The caps are expected at x = 0 and the flat pieces at x = cap. The first flat piece touches the left cap,
    the last one the right cap and the others are spread evenly in between, overlapping. They never reach
    under a cap, whose corners they would square off, so `flat` can be at most the narrowest slot without its
    caps; together they cover a slot up to count * flat + 2 * cap wide - and, as slides add up, every width
    on the way from one slot to the next.
    """
    tween = "time={0} tween=sine easing=inout".format(time)
    out = {"left": [], "right": [], "flats": [[] for _ in range(count)]}
    for number, (x, width) in enumerate(slots, 1):
        when = "condition=" + condition.format(number)
        slide = "effect=slide end={0:.1f},0 " + tween + " " + when
        out["left"].append(("conditional", slide.format(x)))
        out["right"].append(("conditional", slide.format(x + width - cap)))
        room = width - 2 * cap - flat
        for index in range(count):
            at = x + (index * room / float(count - 1) if count > 1 else 0)
            out["flats"][index].append(("conditional", slide.format(at)))
    return out
