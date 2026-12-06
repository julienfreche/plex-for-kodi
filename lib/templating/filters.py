# coding=utf-8

import math

import ibis
import copy
import operator
import six

from .util import register_builtin
from lib.aspectratio import v_ar_ratio
from lib.logging import log as LOG
from ibis.context import Undefined


@ibis.filters.register('get')
def get_attr(obj, attr, fallback=None, default=None):
    if obj is None or isinstance(obj, Undefined):
        return default
    if isinstance(attr, Undefined):
        return obj.get(fallback, default)
    return obj.get(attr, default)


@ibis.filters.register('calc')
@register_builtin
def calc(a, b, op="add"):
    if isinstance(a, six.string_types):
        a = float(a) if "." in a else int(a)
    elif isinstance(b, six.string_types):
        b = float(b) if "." in b else int(b)
    try:
        return getattr(operator, op)(a, b)
    except:
        raise ValueError("Can't calculate {}({}:{}, {}:{})".format(op, type(a), repr(a), type(b), repr(b)))


@ibis.filters.register('vscale', with_context=True)
@register_builtin
def vscale(value, up=1, negpos=False, context=None):
    """
    scale integer based on the aspect ratio difference between the current resolution and our default resolution

    up is there to optionally apply a factor on top of the scaled value. this is important for buttons without a set
    width, as they tend to get crushed

    negpos is used when we use negative absolute window position animations to position controls greater than our
    screen size, e.g. "scrolling" them. In this case we subtract the resulting scaled value from the original one,
    shifting it further into negativeness
    fixme: Not sure if this is universal
    """
    if not context.core.needs_scaling:
        return value

    cached_scale = context.get('cached_scale', None)
    if cached_scale is None:
        w, h = context.core.resolution
        cached_scale = v_ar_ratio(w, h)
        context.set_global("cached_scale", cached_scale)

    if negpos and value < 0:
        return value + round(cached_scale * value, 2) * up
    return round(cached_scale * value, 2) * up


@ibis.filters.register('vperc')
@register_builtin
def vperc(height, perc=50, ref=1080, rel=50, r=2):
    """
    return vertical position based on percentage of ref, percentage of height
    @param r:
    @param rel:
    @param perc:
    @param height:
    @param ref:
    @return: float
    """
    return round(perc * ref / 100.0 - height * rel / 100.0, r)


@ibis.filters.register('valign')
@register_builtin
def valign(height, align="middle"):
    if align == "middle":
        return vperc(height)
    elif align == "bottom":
        return vperc(height, perc=100, rel=100)


@ibis.filters.register('add')
@register_builtin
def add(a, b):
    return calc(a, b)


@ibis.filters.register('sub')
@register_builtin
def sub(a, b):
    return calc(a, b, op="sub")


@ibis.filters.register('div')
@register_builtin
def div(a, b):
    return calc(a, b, op="truediv")


@ibis.filters.register('mul')
@register_builtin
def mul(a, b):
    return calc(a, b, op="mul")


@ibis.filters.register('tab_radius')
@register_builtin
def tab_radius(card_w, card="poster", scale=1.0, tab=None, zoomed=True, exact=False):
    """
    Outer corner radius of a corner tab (watched badge, count, time left) in the top right corner of
    `card_w` GUI pixels wide artwork of kind `card` (a hubs.masks key), drawn zoomed by `scale` when `zoomed`.
    The artwork's own corner is card_w * tab["radius"][card] (its mask's radius, scaled with the card).
    `exact`: the tab replaces the artwork's corner (notched artwork), so it takes that radius; otherwise it
    sits on the corner, a little tighter (tab["bleed"]) to cover the artwork's anti-aliased edge.
    0 when the theme has no such tabs or the card is not known.
    """
    if isinstance(card, Undefined) or not card:
        card = "poster"
    if not tab or not card_w or isinstance(card_w, Undefined) or card not in tab["radius"]:
        return 0
    corner = float(card_w) * tab["radius"][card] - (0 if exact and not isinstance(exact, Undefined) else tab["bleed"])
    radius = corner / (float(scale or 1.0) if zoomed else 1.0)
    radius = round(radius / tab["step"]) * tab["step"]
    return max(tab["radii"][0], min(tab["radii"][1], radius))


@ibis.filters.register('tab_texture')
@register_builtin
def tab_texture(radius, tab=None):
    """
    The corner tab texture for an outer radius from tab_radius, to draw with tab_border.
    """
    return tab["path"].format("%g" % radius)


@ibis.filters.register('tab_border')
@register_builtin
def tab_border(radius, tab=None):
    """
    The 9-slice border (left, top, right, bottom) that keeps a corner tab's two rounded corners at their size.
    """
    return "{0},{1},{1},{0}".format(tab["inner"], int(math.ceil(radius)))


@ibis.filters.register('tab_mask')
@register_builtin
def tab_mask(card, tab=None, which="notch"):
    """The notch or corner mask (see the theme's indicators.tab) of artwork of kind `card`; "" without."""
    if isinstance(card, Undefined) or not card:
        card = "poster"
    return (tab or {}).get(which, {}).get(card) or ""


@ibis.filters.register('tab_condition')
@register_builtin
def tab_condition(itemref, indicators=None, with_count=False, remaining=False):
    """
    The Kodi condition under which watched_indicator.xml.tpl draws a corner tab on `itemref`'s artwork (the
    watched badge's or the unwatched count's background, or the time-left tab when `remaining`): the
    artwork is then drawn with its corner cut out for the tab, otherwise whole. Mirrors that include.
    """
    ref = itemref if itemref and not isinstance(itemref, Undefined) else "ListItem"
    ind = indicators or {}
    parts = []
    if ind.get("show") and not ind.get("use_unwatched") and not ind.get("hide_aw_bg"):
        parts.append("[!String.IsEmpty({0}.Property(watched)) + String.IsEmpty({0}.Property(unwatched.count))]".format(ref))
    if ind.get("show") and with_count and not isinstance(with_count, Undefined) and ind.get("style") != "classic":
        parts.append("!String.IsEmpty({0}.Property(unwatched.count))".format(ref))
    if remaining and not isinstance(remaining, Undefined):
        parts.append("!String.IsEmpty({0}.Property(remainingTime))".format(ref))
    return " | ".join(parts) or "false"


@ibis.filters.register('int')
@register_builtin
def cast_int(a):
    return int(a)


@ibis.filters.register('resolve', with_context=True)
@register_builtin('resolve')
def resolve_variable(arg, context=None):
    return ibis.nodes.ResolveContextVariable(arg)


@ibis.filters.register('merge_dict')
@ibis.filters.register('merge')
@register_builtin('merge')
def merge_dict(*args):
    final_dict = {}
    for arg in args:
        final_dict.update(copy.deepcopy(arg))

    return final_dict
