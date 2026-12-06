#!/usr/bin/env python3
"""Generate the Cinema theme's image assets (white shapes, tinted in the skin via colordiffuse).

Pure standard library, so the images are reproducible without design tools:
    python3 tools/make_cinema_assets.py
Writes to resources/skins/Main/media/script.plex/cinema/. Not needed at runtime: the images are checked in.
"""
import math
import os
import struct
import zlib

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resources", "skins", "Main",
                   "media", "script.plex", "cinema")
SS = 4  # supersampling per axis for anti-aliased edges


def write_png(path, width, height, alpha_at):
    """Write a white RGBA image whose alpha comes from alpha_at(x, y) -> 0..1."""
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            row += bytes((255, 255, 255, int(round(alpha_at(x, y) * 255))))
        rows.append(bytes(row))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def rounded_rect(width, height, radius):
    """Coverage function of a filled rounded rectangle covering the whole image."""
    def inside(px, py):
        cx = min(max(px, radius), width - radius)
        cy = min(max(py, radius), height - radius)
        return (px - cx) ** 2 + (py - cy) ** 2 <= radius ** 2

    def alpha_at(x, y):
        hits = sum(inside(x + (i + 0.5) / SS, y + (j + 0.5) / SS) for i in range(SS) for j in range(SS))
        return hits / float(SS * SS)
    return alpha_at


def rounded_ring(width, height, radius, stroke):
    """Coverage function of a rounded rectangle outline of the given stroke width."""
    outer = rounded_rect(width, height, radius)

    def inside_inner(px, py):
        r = max(radius - stroke, 0)
        cx = min(max(px, stroke + r), width - stroke - r)
        cy = min(max(py, stroke + r), height - stroke - r)
        return (px - cx) ** 2 + (py - cy) ** 2 <= r ** 2

    def alpha_at(x, y):
        hits = sum(inside_inner(x + (i + 0.5) / SS, y + (j + 0.5) / SS) for i in range(SS) for j in range(SS))
        return max(outer(x, y) - hits / float(SS * SS), 0.0)
    return alpha_at


def corner_tab(size, outer, inner):
    """
    Coverage function of a square whose top right corner is rounded by `outer` (it sits in the top right
    corner of rounded artwork) and whose bottom left corner is rounded by `inner`.
    """
    def inside(px, py):
        if px > size - outer and py < outer:
            return (px - (size - outer)) ** 2 + (py - outer) ** 2 <= outer ** 2
        if px < inner and py > size - inner:
            return (px - inner) ** 2 + (py - (size - inner)) ** 2 <= inner ** 2
        return True

    def alpha_at(x, y):
        hits = sum(inside(x + (i + 0.5) / SS, y + (j + 0.5) / SS) for i in range(SS) for j in range(SS))
        return hits / float(SS * SS)
    return alpha_at


def circular_arrow(width, height, cx, cy, radius, stroke, gap_deg, head):
    """
    Coverage function of a clockwise circular arrow: a ring open at the top right, ending in an arrowhead
    that points clockwise. Drawn white on transparent like the add-on's other player icons; mirrored by the
    skin for the backward button.
    """
    import math
    start = math.radians(-90 + gap_deg)  # the arc runs clockwise from here round to the top
    tip_angle = math.radians(-90)
    ax, ay = cx + radius * math.cos(tip_angle), cy + radius * math.sin(tip_angle)
    # arrowhead: a triangle at the arc's end, pointing along the tangent (clockwise = +x at the top)
    tri = [(ax + head, ay), (ax - head * 0.25, ay - head * 0.85), (ax - head * 0.25, ay + head * 0.85)]

    def in_tri(px, py):
        sign = None
        for i in range(3):
            x1, y1 = tri[i]
            x2, y2 = tri[(i + 1) % 3]
            cross = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
            if cross != 0:
                if sign is None:
                    sign = cross > 0
                elif (cross > 0) != sign:
                    return False
        return True

    def inside(px, py):
        if in_tri(px, py):
            return True
        d = math.hypot(px - cx, py - cy)
        if abs(d - radius) > stroke / 2.0:
            return False
        angle = math.atan2(py - cy, px - cx)
        # clockwise sweep from start: angles from start up to 270 degrees (= the top) further round
        sweep = (angle - start) % (2 * math.pi)
        return sweep <= math.radians(360 - gap_deg)

    def alpha_at(x, y):
        hits = sum(inside(x + (i + 0.5) / SS, y + (j + 0.5) / SS) for i in range(SS) for j in range(SS))
        return hits / float(SS * SS)
    return alpha_at


def write_grey_png(path, width, height, value_at):
    """Write an opaque grey image from value_at(x, y) -> 0..1: a diffuse texture that darkens what it is laid on."""
    rows = []
    for y in range(height):
        row = bytearray([0])
        for x in range(width):
            v = int(round(max(0.0, min(1.0, value_at(x, y))) * 255))
            row += bytes((v, v, v))
        rows.append(bytes(row))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def backdrop_scrim(width, height, left=0.74, bottom=0.84, left_until=0.73, bottom_from=0.40):
    """Brightness left of a backdrop: darker towards the left and the bottom, where the text and the rows sit.

    Multiplied into the backdrop as its diffuse texture, so the scrim costs no extra full-screen pass
    (three stacked gradient layers cost a quarter of the frame rate at 4K on a Mali-G52)."""
    def ease(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

    def value_at(x, y):
        fx, fy = x / float(width - 1), y / float(height - 1)
        a_left = ease(1 - fx / left_until)
        a_bottom = ease((fy - bottom_from) / (1 - bottom_from))
        return (1 - left * a_left) * (1 - bottom * a_bottom)
    return value_at


def supersampled(inside):
    """Coverage function 0..1 of a shape given by inside(x, y), anti-aliased."""
    return lambda x, y: sum(inside(x + (i + 0.5) / SS, y + (j + 0.5) / SS)
                            for i in range(SS) for j in range(SS)) / float(SS * SS)


def linear_fade(width, height, horizontal, start, end):
    """Coverage function fading linearly from alpha start to end, left to right or top to bottom."""
    def alpha_at(x, y):
        t = (x / float(width - 1)) if horizontal else (y / float(height - 1))
        return start + (end - start) * t
    return alpha_at


ASSETS = {
    "mask-cover.png": (630, 630, 20),
    # name: (width, height, corner radius)
    "pill.png": (64, 64, 32),            # 9-slice with border="31" for pill buttons 64 px high
    "mask-poster.png": (244, 361, 14),   # diffuse masks for hub artwork, one per card shape
    "mask-16x9.png": (532, 299, 14),
    "mask-square.png": (244, 244, 14),
}

RINGS = {
    # name: (width, height, corner radius, stroke)
    "focus-frame.png": (64, 64, 19, 4),  # 9-slice with border="24", drawn 5 px outside the artwork
}

TAB_INNER = 8          # radius of the tabs' inner (bottom left) corner, GUI pixels
TAB_RADII = (2, 24)    # outer corner radii the tabs come in, GUI pixels
TAB_STEP = 0.25        # ... in steps of


def notched(width, height, radius, box):
    """The rounded rectangle without its top right box x box corner, where a corner tab takes its place."""
    rr = rounded_rect(width, height, radius)
    return lambda x, y: 0.0 if x >= width - box and y < box else rr(x, y)


def corner_only(width, height, radius, box):
    """Only the top right box x box corner of the rounded rectangle: drawn where no tab covers the notch."""
    rr = rounded_rect(width, height, radius)
    return lambda x, y: rr(x, y) if x >= width - box and y < box else 0.0


# masks that leave the top right corner to a corner tab (see watched_indicator.xml.tpl): the artwork is drawn
# with -notch, and again with -corner while no tab is showing. The notch is one pixel larger than the corner's
# radius; the -corner piece two pixels larger again, so its edge falls on artwork drawn twice, not on a seam
NOTCH = {"mask-poster.png": 1, "mask-16x9.png": 1, "mask-square.png": 1}

FADES = {
    # name: (width, height, horizontal, start alpha, end alpha); stretched over the backdrop and tinted black
    "fade-bottom.png": (4, 256, False, 0.0, 1.0),
}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # behind the watched tick / unwatched count: drawn about 38px wide on artwork rounded by 14
    write_png(os.path.join(OUT, "indicator-bg.png"), 64, 64, corner_tab(64, 24, 14))
    print("wrote indicator-bg.png 64x64")
    # the same tab as a 9-slice, one per outer corner radius in GUI pixels: drawn with
    # border="TAB_INNER,r,r,TAB_INNER", its corners keep their size whatever the badge's width, so each badge
    # can follow the radius of the artwork it sits on (the tab_radius filter picks r)
    os.makedirs(os.path.join(OUT, "tabs"), exist_ok=True)
    r = float(TAB_RADII[0])
    while r <= TAB_RADII[1]:
        size = int(math.ceil(r)) + TAB_INNER + 4
        write_png(os.path.join(OUT, "tabs", "r%g.png" % r), size, size, corner_tab(size, r, TAB_INNER))
        r += TAB_STEP
    print("wrote tabs/r%g.png .. r%g.png" % TAB_RADII)
    # smart skip button: same canvas as the add-on's player icons (180x145, glyph about 40 high in the middle)
    write_png(os.path.join(OUT, "skip.png"), 180, 145, circular_arrow(180, 145, 88, 73, 17, 4.5, 58, 9))
    print("wrote skip.png 180x145")
    # the Play button of the detail screens as a pill: 9-slice with border="46,31,32,31", the triangle sits in
    # the left border so it keeps its shape. Focused: solid with the triangle cut out; otherwise a faint pill
    # with a solid triangle.
    pill = rounded_rect(92, 64, 32)

    def in_triangle(px, py):
        # points (25, 21), (25, 43), (43, 32)
        if px < 25 or px > 43:
            return False
        half = 11.0 * (43 - px) / 18.0
        return abs(py - 32) <= half

    triangle = supersampled(in_triangle)
    write_png(os.path.join(OUT, "play-pill-focus.png"), 92, 64, lambda x, y: pill(x, y) * (1 - triangle(x, y)))
    write_png(os.path.join(OUT, "play-pill.png"), 92, 64,
              lambda x, y: max(0.2 * pill(x, y), triangle(x, y)))
    print("wrote play-pill.png, play-pill-focus.png 92x64")
    # the played part of the player's timeline with a round handle at its end: 9-slice with border="2,0,18,0",
    # so the 6 px line stretches and the handle keeps its shape
    def timeline(px, py):
        if (px - 19) ** 2 + (py - 9) ** 2 <= 81:
            return True
        return px < 19 and 6 <= py < 12

    write_png(os.path.join(OUT, "seek-handle.png"), 28, 18, supersampled(timeline))
    print("wrote seek-handle.png 28x18")
    # the ring around the focused cast photo: the add-on's own (role-selected.png) in white
    write_png(os.path.join(OUT, "role-focus.png"), 299, 299, rounded_ring(299, 299, 149.5, 6))
    print("wrote role-focus.png 299x299")
    # the round ends of the section bar's selection marker (its middle is a stretched square)
    disc = rounded_rect(64, 64, 32)
    write_png(os.path.join(OUT, "pill-left.png"), 32, 64, disc)
    write_png(os.path.join(OUT, "pill-right.png"), 32, 64, lambda x, y: disc(x + 32, y))
    print("wrote pill-left.png, pill-right.png 32x64")
    # the card below each artwork: opaque (no alpha channel), so what lies behind it is not drawn
    write_grey_png(os.path.join(OUT, "placeholder.png"), 8, 8, lambda x, y: 0.075)
    print("wrote placeholder.png 8x8")
    write_grey_png(os.path.join(OUT, "scrim.png"), 480, 270, backdrop_scrim(480, 270))
    print("wrote scrim.png 480x270")
    for name, (w, h, horizontal, start, end) in sorted(FADES.items()):
        write_png(os.path.join(OUT, name), w, h, linear_fade(w, h, horizontal, start, end))
        print("wrote", name, "%dx%d" % (w, h))
    for name, (w, h, r) in sorted(ASSETS.items()):
        write_png(os.path.join(OUT, name), w, h, rounded_rect(w, h, r))
        print("wrote", name, "%dx%d r=%d" % (w, h, r))
        if name in NOTCH:
            box = r + NOTCH[name]
            write_png(os.path.join(OUT, name.replace(".png", "-notch.png")), w, h, notched(w, h, r, box))
            write_png(os.path.join(OUT, name.replace(".png", "-corner.png")), w, h, corner_only(w, h, r, box + 2))
            print("wrote", name.replace(".png", "-notch.png / -corner.png"))
    for name, (w, h, r, stroke) in sorted(RINGS.items()):
        write_png(os.path.join(OUT, name), w, h, rounded_ring(w, h, r, stroke))
        print("wrote", name, "%dx%d r=%d stroke=%d" % (w, h, r, stroke))
