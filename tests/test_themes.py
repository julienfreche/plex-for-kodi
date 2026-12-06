# coding=utf-8
"""
Themes that bring their own templates and values.

A theme can do two things beyond the colours and sizes it always could: point at a directory of templates
that replace or extend the default ones ("template_dir"), and set values the default templates read (artwork
masks, the focus frame, the title logo box, the columns of the detail screens). The rule for both is the same
- a theme that doesn't use them renders exactly what it rendered before - and that is what is pinned here,
together with what the first such theme, Cinema, relies on.

Everything renders into a temp directory. Nothing in the working tree is written to.
"""

from __future__ import absolute_import

import copy
import math
import os
import re
import shutil
import tempfile

try:
    from unittest import mock
except ImportError:  # py2
    import mock
import xml.etree.ElementTree as ET

from lib import util
from lib.templating.context import TEMPLATE_CONTEXTS
from lib.templating.core import engine as shared_engine, prepare_template_data

from . import REPO_ROOT
from .base import KodiTestCase, TEMPLATE_DIR, make_engine
from .test_templates import render_theme

THEMES = sorted(TEMPLATE_CONTEXTS["themes"])


def theme_data(theme):
    return prepare_template_data(theme, copy.deepcopy(TEMPLATE_CONTEXTS))["theme"]


THEMES_WITH_TEMPLATES = sorted(name for name in THEMES if theme_data(name).get("template_dir"))
PLAIN_THEMES = [name for name in THEMES if name not in THEMES_WITH_TEMPLATES]


def controls_by_id(xml):
    """{control id: element} of a rendered window."""
    return {el.get("id"): el for el in ET.fromstring(xml).iter("control") if el.get("id")}


def position(control):
    return control.findtext("posx"), control.findtext("posy")


_RENDERED = {}


def rendered_themes():
    """{theme: {window: xml}}, rendered once per test run: rendering is the slow part and its output is only read."""
    if not _RENDERED:
        for theme in THEMES:
            target = tempfile.mkdtemp(prefix="pm4k-themes-")
            try:
                _RENDERED[theme] = render_theme(make_engine(target), theme)
            finally:
                shutil.rmtree(target, ignore_errors=True)
    return _RENDERED


class RenderedThemesTestCase(KodiTestCase):
    @classmethod
    def setUpClass(cls):
        super(RenderedThemesTestCase, cls).setUpClass()
        cls.rendered = rendered_themes()


class ThemeTemplateVariantsTest(KodiTestCase):
    def test_a_themes_variants_are_not_counted_as_windows(self):
        """
        themes/<name>/script-plex-home.xml.tpl is a variant of the home window, not a second one. Counting it
        made the engine render "home" twice and, on a device, re-render every template at every start,
        because the number of templates never matched the number of rendered windows.
        """
        engine = make_engine(self.mktemp())
        self.assertEqual(len(engine.TEMPLATES), len(set(engine.TEMPLATES)))
        variants = []
        for theme in THEMES_WITH_TEMPLATES:
            variants += [fn for fn in os.listdir(os.path.join(TEMPLATE_DIR, "themes", theme_data(theme)["template_dir"]))
                         if fn.startswith("script-plex-")]
        self.assertTrue(variants, "no theme ships a window variant any more - is this test still needed?")
        on_disk = [fn for fn in os.listdir(TEMPLATE_DIR) if fn.startswith("script-plex-") and fn.endswith(".xml.tpl")]
        self.assertEqual(len(on_disk), len(engine.TEMPLATES))

    def test_every_theme_directory_named_in_the_context_exists(self):
        self.assertTrue(THEMES_WITH_TEMPLATES)
        for theme in THEMES_WITH_TEMPLATES:
            path = os.path.join(TEMPLATE_DIR, "themes", theme_data(theme)["template_dir"])
            self.assertTrue(os.path.isdir(path), "{0}: {1} is missing".format(theme, path))

    def test_a_theme_variant_only_overrides_blocks_the_default_template_has(self):
        """A block the default template lost or renamed would leave the theme's version silently unused."""
        block_re = re.compile(r"\{%\s*block\s+(\w+)\s*%\}")
        extends_re = re.compile(r"\{%\s*extends\s+\"templates/([^\"]+)\"\s*%\}")

        def blocks_of(name, seen=None):
            with open(os.path.join(TEMPLATE_DIR, name), "r", encoding="utf-8") as fp:
                text = fp.read()
            found = set(block_re.findall(text))
            parent = re.search(r"\{%\s*extends\s+\"([^\"]+)\"\s*%\}", text)
            if parent:
                found |= blocks_of(parent.group(1))
            return found

        checked = 0
        for theme in THEMES_WITH_TEMPLATES:
            theme_dir = os.path.join(TEMPLATE_DIR, "themes", theme_data(theme)["template_dir"])
            for fn in os.listdir(theme_dir):
                if not fn.startswith("script-plex-"):
                    continue
                with open(os.path.join(theme_dir, fn), "r", encoding="utf-8") as fp:
                    text = fp.read()
                base = extends_re.search(text)
                self.assertTrue(base, "{0}/{1} doesn't extend its default template".format(theme, fn))
                unknown = set(block_re.findall(text)) - blocks_of(base.group(1))
                self.assertEqual(set(), unknown, "{0}/{1} overrides blocks that don't exist".format(theme, fn))
                checked += 1
        self.assertTrue(checked)


class PlainThemesAreUntouchedTest(RenderedThemesTestCase):
    """What the themes without a template directory must not pick up from the ones with."""

    def test_they_reference_no_other_themes_assets(self):
        for theme in PLAIN_THEMES:
            for name, xml in self.rendered[theme].items():
                self.assertNotIn("script.plex/cinema/", xml, "{0}/{1}".format(theme, name))

    def test_artwork_carries_no_mask(self):
        for theme in PLAIN_THEMES:
            self.assertEqual({None}, set(theme_data(theme)["hubs"]["masks"].values()), theme)
            for name, xml in self.rendered[theme].items():
                self.assertNotIn("mask-poster", xml, "{0}/{1}".format(theme, name))

    def test_the_focus_frame_is_the_shipped_one(self):
        for theme in PLAIN_THEMES:
            home = self.rendered[theme]["home"]
            self.assertIn('<texture border="10">script.plex/home/selected.png</texture>', home)

    def test_capitalised_labels_stay_capitalised(self):
        for theme in PLAIN_THEMES:
            self.assertIn("[UPPERCASE]", self.rendered[theme]["pre_play"])
            self.assertIn("[/UPPERCASE]", self.rendered[theme]["pre_play"])

    def test_the_detail_screens_keep_their_columns(self):
        """Artwork left, text right, and the buttons where each screen always had them."""
        for theme in PLAIN_THEMES:
            data = theme_data(theme)
            for window, layout in (("pre_play", data["pre_play"]["layout"]), ("seasons", data["seasons"]["layout"]),
                                   ("episodes", data["episodes"]["layout"])):
                self.assertLess(layout["art_x"], layout["info_x"], "{0}/{1}".format(theme, window))
            buttons = controls_by_id(self.rendered[theme]["pre_play"])["300"]
            self.assertEqual("428", buttons.findtext("posx"))
            buttons = controls_by_id(self.rendered[theme]["seasons"])["300"]
            self.assertEqual("440", buttons.findtext("posx"))
            buttons = controls_by_id(self.rendered[theme]["episodes"])["300"]
            self.assertEqual("30", buttons.findtext("posx"))

    def test_the_title_logo_box_is_the_one_python_asks_the_server_for(self):
        for theme in PLAIN_THEMES:
            logo = theme_data(theme)["clear_logo"]
            self.assertEqual((560, 68, util.CLEAR_LOGO_MIN_RATIO), (logo["width"], logo["height"], logo["min_ratio"]))


class RenderedOutputTest(RenderedThemesTestCase):
    def test_every_rendered_window_is_plain_ascii(self):
        """
        The engine checks a written file by comparing its size on disk with the length of the text, which only
        holds for ASCII. A single typographic character in a template makes the write "time out" and the addon
        fall back to Kodi's home screen. Use XML entities (&#8226;) instead.
        """
        for theme in THEMES:
            for name, xml in self.rendered[theme].items():
                try:
                    xml.encode("ascii")
                except UnicodeEncodeError as e:
                    self.fail("{0}/{1}: non-ASCII character {2!r} at offset {3}".format(
                        theme, name, xml[e.start:e.end], e.start))

    def test_a_theme_with_templates_keeps_every_control_python_talks_to(self):
        """
        Python addresses controls by id. A theme may restyle and move them, and add display-only ones, but a
        window that lost an id would break navigation or raise at runtime.
        """
        for theme in THEMES_WITH_TEMPLATES:
            parent = TEMPLATE_CONTEXTS["themes"][theme]["INHERIT"]
            for name in self.rendered[theme]:
                expected = set(controls_by_id(self.rendered[parent][name]))
                actual = set(controls_by_id(self.rendered[theme][name]))
                self.assertEqual(set(), expected - actual, "{0}/{1} lost control ids".format(theme, name))


class HomeRefreshButtonTest(RenderedThemesTestCase):
    def test_plain_themes_have_none(self):
        for theme in PLAIN_THEMES:
            self.assertNotIn("205", controls_by_id(self.rendered[theme]["home"]), theme)

    def test_cinema_has_one_left_of_the_server_name(self):
        home = self.rendered["cinema"]["home"]
        self.assertIn("205", controls_by_id(home))
        self.assertLess(home.index('id="205"'), home.index('id="201"'))
        self.assertIn(theme_data("cinema")["home"]["refresh_button"]["icon"], home)


class PlayButtonSizeTest(RenderedThemesTestCase):
    GROWS = 'effect="zoom" start="100" end="124"'

    def test_modern_still_grows_the_focused_play_button(self):
        self.assertIn(self.GROWS, self.rendered["modern"]["pre_play"])

    def test_cinema_keeps_every_button_the_same_size(self):
        for name, xml in self.rendered["cinema"].items():
            if name == "user_select":
                continue  # its avatar and keypad grow in every theme; they are not action buttons
            self.assertNotIn(self.GROWS, xml, name)


class PlayPillTest(RenderedThemesTestCase):
    """The Play button of the detail screens as a labelled pill (theme.buttons.play_pill)."""
    SCREENS = {"pre_play": "302", "seasons": "302", "episodes": "301"}
    # Play or Resume, set by the window for the item shown; a show's page plays whatever comes next
    LABELS = {"pre_play": "$INFO[Window.Property(play.label)]",
              "seasons": "$ADDON[script.plexmod 33020]",
              "episodes": "$INFO[Container(400).ListItem.Property(play.label)]"}

    def play(self, theme, screen):
        return controls_by_id(self.rendered[theme][screen])[self.SCREENS[screen]]

    def test_plain_themes_keep_the_icon_button(self):
        for theme in PLAIN_THEMES:
            for screen in self.SCREENS:
                play = self.play(theme, screen)
                self.assertIn("play", play.findtext("texturenofocus"), (theme, screen))
                self.assertEqual(" ", play.findtext("label"), (theme, screen))
                self.assertIsNotNone(play.find("hitrect"), (theme, screen))

    def test_cinemas_is_a_pill_with_a_label_as_wide_as_the_label(self):
        pill = theme_data("cinema")["buttons"]["play_pill"]
        for screen in self.SCREENS:
            play = self.play("cinema", screen)
            self.assertEqual(pill["focus"], play.findtext("texturefocus"), screen)
            self.assertEqual(pill["nofocus"], play.findtext("texturenofocus"), screen)
            self.assertEqual("auto", play.findtext("width"), screen)
            self.assertEqual(self.LABELS[screen], play.findtext("label"), screen)
            # the icon lives in the texture's left border, so stretching the pill does not distort it
            self.assertEqual(pill["border"], play.find("texturefocus").get("border"), screen)

    def test_both_play_buttons_of_the_episodes_page_follow_the_selected_episode(self):
        controls = controls_by_id(self.rendered["cinema"]["episodes"])
        self.assertEqual(self.LABELS["episodes"], controls["1301"].findtext("label"))

    def test_cinemas_pill_is_centred_on_the_icon_row(self):
        data = theme_data("cinema")
        for screen in self.SCREENS:
            buttons = data[screen]["buttons"]
            self.assertEqual((buttons["height"] - data["buttons"]["play_pill"]["height"]) // 2, buttons["pill_y"])
            self.assertEqual(str(buttons["pill_y"]), self.play("cinema", screen).findtext("posy"), screen)

    def test_library_headers_keep_the_play_icon(self):
        # the same include draws their Play button; nothing places a pill there
        for screen in ("posters", "squares"):
            self.assertNotIn(theme_data("cinema")["buttons"]["play_pill"]["focus"], self.rendered["cinema"][screen])

    def test_left_and_right_can_pass_everything_in_the_button_row(self):
        """
        A group list links its children left/right by id, and Kodi's move stops at a child without one - so a
        spacer after the pill without an id left the buttons to its right unreachable.
        """
        for screen, play_id in self.SCREENS.items():
            root = ET.fromstring(self.rendered["cinema"][screen])
            rows = [c for c in root.iter("control")
                    if c.get("type") == "grouplist" and any(k.get("id") == play_id for k in c.findall("control"))]
            self.assertEqual(1, len(rows), screen)
            ids = [k.get("id") for k in rows[0].findall("control")]
            self.assertTrue(all(ids), (screen, ids))
            self.assertEqual(len(ids), len(set(ids)), (screen, ids))
            self.assertEqual(1, len(root.findall(".//control[@id='{0}90']".format(play_id))), screen)

    def test_the_pill_keeps_the_conditions_the_icon_button_had(self):
        for screen in self.SCREENS:
            self.assertEqual(self.play("modern", screen).findtext("visible"),
                             self.play("cinema", screen).findtext("visible"), screen)


class BusyIndicatorTest(RenderedThemesTestCase):
    def test_plain_themes_keep_the_orange_animation(self):
        for theme in PLAIN_THEMES:
            for screen in ("busy", "background"):
                xml = self.rendered[theme][screen]
                self.assertIn(">script.plex/busy.gif</texture>", xml, (theme, screen))
                self.assertNotIn('pulse="true"', xml, (theme, screen))

    def test_cinemas_dots_are_white_and_pulse(self):
        for screen in ("busy", "background"):
            xml = self.rendered["cinema"][screen]
            self.assertNotIn("busy.gif", xml, screen)
            self.assertIn('<texture diffuse="script.plex/busy-diffuse.png">script.plex/white-square.png</texture>', xml)
            self.assertIn('pulse="true"', xml, screen)


class ConditionalFadesTest(RenderedThemesTestCase):
    def test_a_fade_that_a_condition_switches_names_its_start(self):
        # Kodi starts a conditional fade at 0 unless told otherwise: one written with only end="0"
        # hides the control for good the first time its condition turns false again
        for theme in THEMES_WITH_TEMPLATES:
            for name, xml in self.rendered[theme].items():
                for anim in ET.fromstring(xml).iter("animation"):
                    conditional = (anim.text or "").strip() == "Conditional" or anim.get("type") == "Conditional"
                    fades = [anim] if anim.get("effect") == "fade" else \
                        [e for e in anim.findall("effect") if e.get("type") == "fade"]
                    for fade in fades if conditional else []:
                        self.assertIsNotNone(fade.get("start"), "{0}/{1}: {2}".format(
                            theme, name, anim.get("condition")))


class CinemaThemeTest(RenderedThemesTestCase):
    def setUp(self):
        super(CinemaThemeTest, self).setUp()
        self.cinema = self.rendered["cinema"]
        self.data = theme_data("cinema")

    def test_it_inherits_from_modern(self):
        modern = theme_data("modern")
        self.assertEqual(modern["assets"], self.data["assets"])
        # the buttons are Modern's, except that Play is a pill and does not grow when focused
        self.assertEqual(dict(modern["buttons"], zoomPlayButton=False, play_pill=self.data["buttons"]["play_pill"]),
                         self.data["buttons"])

    def test_artwork_is_masked_on_every_screen_that_shows_it(self):
        for name in ("home", "pre_play", "seasons", "episodes", "posters", "person"):
            self.assertIn('diffuse="script.plex/cinema/mask-', self.cinema[name], name)

    def test_the_old_focus_frame_is_gone_from_item_layouts(self):
        for name, xml in self.cinema.items():
            self.assertNotIn('<texture border="10">script.plex/home/selected.png</texture>', xml, name)

    def test_headings_are_not_capitalised(self):
        for name in ("pre_play", "seasons", "episodes", "home"):
            self.assertNotIn("[UPPERCASE]", self.cinema[name], name)

    def test_every_screen_gets_the_scrim(self):
        for name in ("home", "pre_play", "seasons", "episodes", "posters"):
            self.assertIn('diffuse="script.plex/cinema/scrim.png"', self.cinema[name], name)

    # Each of the next three keeps the GPU from shading full-screen pixels more than once. At 4K on the
    # box's Mali-G52 the first version of this theme lost a quarter of the frame rate to them.
    def test_the_scrim_is_part_of_the_backdrop_not_a_layer_over_it(self):
        for name, xml in self.cinema.items():
            for el in ET.fromstring(xml).iter("control"):
                texture = el.findtext("texture") or ""
                if "cinema/fade-" in texture:
                    # the player's bands are the only gradients left, and they are not full-screen
                    self.assertEqual("seek_dialog", name, texture)

    def test_the_previous_backdrop_is_not_drawn_under_a_cross_fading_one(self):
        """
        The cross-fading layer fades its old image out by itself. Drawing the previous backdrop under it too
        made three screen-sized layers per frame, which halved the frame rate at 4K for as long as a fade ran.
        It stays for when cross-fading is switched off: then it is the only layer that has a backdrop.
        """
        static = "$INFO[Window.Property(background_static)]"
        for name in ("home", "pre_play", "posters"):
            layers = [el for el in ET.fromstring(self.cinema[name]).iter("control") if el.findtext("texture") == static]
            self.assertEqual(1, len(layers), name)
            self.assertEqual("!String.IsEmpty(Window.Property(dynamic_backgrounds)) + "
                             "String.IsEmpty(Window.Property(background))", layers[0].findtext("visible"), name)
        for theme in PLAIN_THEMES:
            layers = [el for el in ET.fromstring(self.rendered[theme]["home"]).iter("control")
                      if el.findtext("texture") == static]
            self.assertEqual("!String.IsEmpty(Window.Property(dynamic_backgrounds))", layers[0].findtext("visible"), theme)

    def test_the_scrim_and_the_card_placeholder_are_opaque_images(self):
        import struct
        media = os.path.join(REPO_ROOT, "resources", "skins", "Main", "media")
        for path in (self.data["background"]["diffuse"], self.data["hubs"]["placeholder"]):
            with open(os.path.join(media, path), "rb") as fp:
                header = fp.read(26)
            # PNG colour type 2 is RGB without alpha: Kodi draws such a texture without blending
            self.assertEqual(2, struct.unpack(">B", header[25:26])[0], path)

    def test_masked_artwork_sits_on_an_opaque_card_that_stays_inside_its_corners(self):
        """
        Under the artwork lies an opaque card, so Kodi can skip what is behind it (eb8139e7: 4K frame rate). A
        square card showed its corners around every card as a dark rectangle behind the rounded artwork
        (Continue Watching, 2026-12-06); a card masked like the artwork stops being opaque and cost 2-6 fps on
        the box. So the card is two opaque rectangles in a plus shape, each inset by the mask's corner radius:
        the artwork's rounded rectangle without its four corners.
        """
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "make_cinema_assets", os.path.join(REPO_ROOT, "tools", "make_cinema_assets.py"))
        assets = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(assets)
        placeholder = self.data["hubs"]["placeholder"]
        masks = set(self.data["hubs"]["masks"].values()) | set(self.data["indicators"]["tab"]["notch"].values())

        def rect(control):
            return [float(control.findtext(tag)) for tag in ("posx", "posy", "width", "height")]

        checked = 0
        for name, xml in self.cinema.items():
            root = ET.fromstring(xml)
            self.assertNotRegex(xml, r'diffuse="[^"]*mask-[^"]*">\$INFO\[ListItem\.Property\(thumb\.fallback\)\]', name)
            for parent in root.iter():
                children = list(parent)
                cards = [i for i, c in enumerate(children) if c.tag == "control" and c.findtext("texture") == placeholder]
                if not cards:
                    continue
                self.assertEqual(0, len(cards) % 2, name)
                for first in cards[::2]:
                    a, b = children[first], children[first + 1]
                    self.assertEqual(placeholder, b.findtext("texture"), name)
                    for card in (a, b):
                        self.assertIsNone(card.find("texture").get("diffuse"), name)  # opaque: no mask
                    art = next(c for c in children[first + 2:] if c.tag == "control" and c.find("texture") is not None
                               and c.find("texture").get("diffuse") in masks)
                    mask = os.path.basename(art.find("texture").get("diffuse")).replace("-notch", "")
                    mw, mh, radius = assets.ASSETS[mask]
                    x, y, w, h = rect(art)
                    rx, ry = radius * w / mw, radius * h / mh
                    ax, ay, aw, ah = rect(a)
                    bx, by, bw, bh = rect(b)
                    # one full height, inset left and right; one full width, inset top and bottom
                    self.assertEqual((y, h), (ay, ah), name)
                    self.assertGreaterEqual(ax - x, rx - 0.01, name)
                    self.assertAlmostEqual(ax - x, x + w - (ax + aw), delta=0.01, msg=name)
                    self.assertLess(ax - x, rx + 1, name)
                    self.assertEqual((x, w), (bx, bw), name)
                    self.assertGreaterEqual(by - y, ry - 0.01, name)
                    self.assertAlmostEqual(by - y, y + h - (by + bh), delta=1.01, msg=name)
                    self.assertLess(by - y, ry + 1.5, name)
                    checked += 1
        self.assertGreater(checked, 30)

    def test_cropped_artwork_keeps_its_rounded_corners(self):
        """
        Kodi scales a diffuse mask with the image by default. Artwork drawn with aspectratio "scale" is
        enlarged and cropped when its shape differs from the card's, so the mask's rounded corners were
        cropped away too: square corners around the watched badge and the time-left tab (The Martian, Mamma
        Mia, 2026-12-06). scalediffuse="false" keeps the mask on the card's outline.
        """
        checked = 0
        for name, xml in self.cinema.items():
            for control in ET.fromstring(xml).iter("control"):
                texture, aspect = control.find("texture"), control.find("aspectratio")
                if texture is None or aspect is None or "mask-" not in (texture.get("diffuse") or ""):
                    continue
                if aspect.text == "scale":
                    self.assertEqual("false", aspect.get("scalediffuse"), name)
                    checked += 1
        self.assertGreater(checked, 100)

    def test_corner_tabs_take_the_artworks_corner(self):
        """
        The watched badge, the unwatched count and the time-left tab sit in the artwork's rounded top right
        corner. Drawn over the artwork, two anti-aliased edges meet along the curve and the artwork always
        shows through there: a light seam (Top Gun: Maverick, The Martian; 2026-12-06), and a stretched texture
        did not even follow the curve (Mamma Mia). So the tab takes the corner: while a tab shows, the artwork
        is drawn with its corner cut out (the notch mask) and the tab is opaque with the artwork's radius;
        otherwise the artwork is drawn whole. Drawing the corner again on its own instead cost 2.5 fps.
        """
        context = copy.deepcopy(TEMPLATE_CONTEXTS)
        context["indicators"]["START"] = {"INHERIT": "modern_2024", "style": "modern_2024"}
        cinema = render_theme(make_engine(self.mktemp(), context=context), "cinema")
        tab = self.data["indicators"]["tab"]
        media = os.path.join(REPO_ROOT, "resources", "skins", "Main", "media")
        notches = {v: k for k, v in tab["notch"].items()}
        seen, patched = {}, 0
        for name, xml in cinema.items():
            self.assertNotIn("indicator-bg.png", xml, name)
            for parent in ET.fromstring(xml).iter():
                children = [c for c in parent if c.tag == "control"]
                for c in children:
                    for t in c.findall("texture") + c.findall("texturefocus") + c.findall("texturenofocus"):
                        if "/tabs/r" in (t.text or ""):
                            radius = float(t.text.rsplit("/r", 1)[1][:-4])
                            self.assertEqual("8,{0},{0},8".format(int(math.ceil(radius))), t.get("border"), name)
                            self.assertTrue(os.path.exists(os.path.join(media, t.text)), t.text)
                            color = t.get("colordiffuse") or c.findtext("colordiffuse")
                            self.assertEqual(tab["color"], color, name)  # opaque: nothing shows through
                            seen.setdefault(name, set()).add(radius)
                    texture = c.find("texture")
                    if texture is None or texture.get("diffuse") not in notches:
                        continue
                    # the same artwork whole, shown exactly when the notched one is not: one draw per card
                    whole = self.data["hubs"]["masks"][notches[texture.get("diffuse")]]
                    twins = [o for o in children if o.find("texture") is not None and o.find("texture").get("diffuse") == whole
                             and o.find("texture").text == texture.text and o.findtext("visible", "").startswith("![")]
                    self.assertEqual(1, len(twins), (name, texture.text))
                    self.assertEqual("![%s]" % c.findtext("visible"), twins[0].findtext("visible"), name)
                    for tag in ("posx", "posy", "width", "height", "aspectratio"):
                        self.assertEqual(c.findtext(tag), twins[0].findtext(tag), (name, tag))
                    patched += 1
        self.assertGreater(patched, 40)
        # hub posters and 16x9 cards: 14px corners, badges drawn zoomed 1.17
        self.assertEqual({12.0}, seen["home"])
        # the film page: 347px poster, 19.9px corner: time-left tab 20, badge zoomed 1.17
        self.assertIn(20.0, seen["pre_play"])
        self.assertIn(17.0, seen["pre_play"])
        # the episode page: 656px wide still, 17.3px corner, for the time-left tab
        self.assertIn(17.25, seen["episodes"])
        self.assertNotIn("white-square-bl-rounded.png", cinema["pre_play"])

    def test_plain_themes_keep_their_indicator_textures(self):
        for theme in PLAIN_THEMES:
            for name, xml in self.rendered[theme].items():
                self.assertNotIn("/tabs/r", xml, (theme, name))
            self.assertIn('border="4">script.plex/white-square-bl-rounded.png', self.rendered[theme]["pre_play"])

    def test_plain_themes_keep_the_type_placeholder_and_the_black_base(self):
        for theme in PLAIN_THEMES:
            home = self.rendered[theme]["home"]
            self.assertIn("$INFO[ListItem.Property(thumb.fallback)]</texture>", home, theme)
            self.assertNotIn("diffuse=", home.split('id="50"')[0], theme)
            self.assertIn("<visible>String.IsEmpty(Window.Property(use_bg_fallback))</visible>", home, theme)

    def test_the_action_buttons_sit_in_one_place_on_all_detail_screens(self):
        film = controls_by_id(self.cinema["pre_play"])["300"]
        show = controls_by_id(self.cinema["seasons"])["300"]
        episodes = controls_by_id(self.cinema["episodes"])
        self.assertEqual(position(film), position(show))
        self.assertEqual(position(film), position(episodes["300"]))
        # the variant shown for episodes with several media files
        self.assertEqual(position(film), position(episodes["1300"]))
        self.assertEqual("left", episodes["300"].findtext("align"))

    def test_the_buttons_have_one_size_on_all_detail_screens(self):
        self.assertEqual(self.data["pre_play"]["buttons"], self.data["seasons"]["buttons"])
        self.assertEqual(self.data["pre_play"]["buttons"], self.data["episodes"]["buttons"])
        self.assertEqual(self.data["pre_play"]["buttons"], self.data["episodes"]["buttons_1300"])

    def test_text_is_on_the_left_and_artwork_on_the_right(self):
        for window, art_width in (("pre_play", 347), ("seasons", 347), ("episodes", 656)):
            layout = self.data[window]["layout"]
            self.assertEqual(60, layout["info_x"], window)
            self.assertEqual(layout["art_right"], layout["art_x"] + art_width, window)
            self.assertEqual(1860, layout["art_right"], window)
            # ratings end before the artwork starts
            self.assertLess(layout["ratings_x"], layout["art_x"], window)

    def test_the_title_logo_box_keeps_the_title_rows_baseline(self):
        """The row's baseline is 68 below its top; a taller box has to start that much higher."""
        logo = self.data["clear_logo"]
        self.assertEqual(68, logo["top"] + logo["height"])
        base = theme_data("base")["clear_logo"]
        self.assertEqual(68, base["top"] + base["height"])

    def test_the_section_bar_mirrors_the_section_list(self):
        home = self.cinema["home"]
        # the list itself keeps the focus and the selection...
        self.assertIn("101", controls_by_id(home))
        # ...and every pill reads its label and state from it
        drawn = self.data["home"]["section_bar"]["max_sections"]
        for i in range(drawn):
            self.assertIn("Container(101).ListItemAbsolute({0}).Label".format(i), home)
            self.assertIn("Integer.IsEqual(Container(101).CurrentItem,{0})".format(i + 1), home)
        self.assertNotIn("ListItemAbsolute({0})".format(drawn), home)
        # a selection beyond the drawn sections shows no marker (it would sit at the row's start)
        self.assertIn("!Integer.IsGreater(Container(101).CurrentItem,{0})".format(drawn), home)

    def test_the_section_bar_has_the_controls_python_lays_out(self):
        # not through HomeWindow: importing lib.windows.home starts the player's monitor thread
        from lib.windows import sectionbar
        ids = controls_by_id(self.cinema["home"])
        for first_id in sectionbar.LABEL_IDS:
            for index in range(self.data["home"]["section_bar"]["max_sections"]):
                self.assertIn(str(first_id + index), ids)
            self.assertIn(str(sectionbar.MEASURE_ID + index), ids)
        self.assertIn(str(sectionbar.STRIP_ID), ids)
        # the measuring labels are sized by Kodi with the padding and limits of the theme
        measure = ids[str(sectionbar.MEASURE_ID)]
        self.assertEqual("auto", measure.findtext("width"))
        self.assertEqual(str(self.data["home"]["section_bar"]["padding"]), measure.findtext("textoffsetx"))
        marker = sectionbar.MARKER_IDS
        for control_id in (marker["left"], marker["body"], marker["right"]) + tuple(marker["stretch"]):
            self.assertIn(str(control_id), ids)
        # the stretched middle is drawn at the width the layout assumes, between caps of the assumed width
        bar = self.data["home"]["section_bar"]
        self.assertEqual(str(bar["body"]), ids[str(marker["stretch"][0])].findtext("width"))
        self.assertEqual(str(bar["cap"]), ids[str(marker["body"])].findtext("posx"))
        self.assertEqual(str(bar["cap"] + bar["body"]), ids[str(marker["right"])].findtext("posx"))

    def test_the_focused_marker_is_two_caps_and_flat_pieces_between_them(self):
        from lib.windows import sectionbar
        ids = controls_by_id(self.cinema["home"])
        bar = self.data["home"]["section_bar"]
        pieces = [ids[str(sectionbar.PIECE_ID + index)] for index in range(bar["pieces"])]
        self.assertNotIn(str(sectionbar.PIECE_ID + bar["pieces"]), ids)
        for piece in pieces:
            # drawn after the left cap, as wide as the narrowest slot leaves between its caps
            self.assertEqual(str(bar["cap"]), piece.findtext("posx"))
            image, = piece.findall("control")
            self.assertEqual(str(bar["min"] - 2 * bar["cap"]), image.findtext("width"))
            # opaque: the pieces overlap
            self.assertIsNone(image.find("texture").get("colordiffuse"))
        for side, control_id in sectionbar.FOCUSED_CAP_IDS.items():
            image, = ids[str(control_id)].findall("control")
            self.assertIn("pill-" + side, image.findtext("texture"))
            self.assertEqual(str(bar["cap"]), image.findtext("width"))
            self.assertIsNone(ids[str(control_id)].find("posx"))

    def test_labels_and_marker_change_state_together(self):
        """
        The label's colour belongs to what is behind it. Switching it at once while the marker was still on
        its way left dark text on the dark backdrop (and light text on the white marker) for a moment.
        """
        from lib.windows import sectionbar
        ids = controls_by_id(self.cinema["home"])
        for first_id in sectionbar.LABEL_IDS:
            animation = ids[str(first_id)].find("animation")
            self.assertEqual(("fade", "200", "VisibleChange"),
                             (animation.get("effect"), animation.get("time"), animation.text))
        root = ET.fromstring(self.cinema["home"])
        parents = {child: parent for parent in root.iter() for child in parent}
        # each marker is faded out while the other one is in use, at once: a 200 ms fade of the opaque marker
        # showed its overlapping flat pieces as a bright square between two grey caps
        for control_id, hidden_when in ((sectionbar.MARKER_IDS["left"], "Control.HasFocus(101)"),
                                        (sectionbar.PIECE_ID, "!Control.HasFocus(101)")):
            group = parents[root.find(".//control[@id='{0}']".format(control_id))]
            fade = group.find("animation")
            self.assertEqual(("fade", "100", "0", "0", hidden_when, "true", "Conditional"),
                             (fade.get("effect"), fade.get("start"), fade.get("end"), fade.get("time"),
                              fade.get("condition"), fade.get("reversible"), fade.text))

    def test_neither_marker_is_ever_hidden(self):
        """
        Kodi does not run the animations of controls inside a hidden group. A marker hidden while the other was
        in use stayed on the section it last showed; shown again, its caps and middle slid across the bar from
        there, in front of the other marker fading out (seen going from a hub up to the bar and on to Movies).
        So both markers are only faded, never hidden, and always follow the selection.
        """
        from lib.windows import sectionbar
        root = ET.fromstring(self.cinema["home"])
        parents = {child: parent for parent in root.iter() for child in parent}
        bar = root.find(".//control[@id='{0}']".format(sectionbar.STRIP_ID))
        for control_id in (sectionbar.MARKER_IDS["left"], sectionbar.PIECE_ID):
            node = root.find(".//control[@id='{0}']".format(control_id))
            while node is not bar:
                self.assertNotIn("HasFocus", node.findtext("visible") or "", control_id)
                self.assertNotIn("VisibleChange", [a.text for a in node.findall("animation")], control_id)
                node = parents[node]

    def test_the_section_bar_does_not_show_through_the_search_screen(self):
        # search is drawn inside the home window, above the backdrop the bar belongs to
        root = ET.fromstring(self.cinema["home"])
        bar = [el for el in root.iter("control") if any(c.get("id") == "3680" for c in el.findall("control"))][0]
        self.assertEqual("String.IsEmpty(Window.Property(search.dialog))", bar.findtext("visible"))

    def test_the_search_pages_section_bar_makes_way_for_the_history_column(self):
        bar = controls_by_id(self.cinema["search"])["3900"]
        self.assertEqual("String.IsEmpty(Window.Property(show.history))", bar.findtext("visible"))

    def test_the_focus_ring_of_cast_photos_is_the_themes(self):
        for name in ("pre_play", "episodes", "seasons"):
            self.assertIn("script.plex/cinema/role-focus.png", self.cinema[name], name)
            self.assertNotIn("role-selected.png", self.cinema[name], name)
            self.assertIn("script.plex/buttons/role-selected.png", self.rendered["modern"][name], name)

    def test_plain_themes_have_no_python_laid_out_bar(self):
        for theme in PLAIN_THEMES:
            self.assertFalse(theme_data(theme)["home"]["section_bar"]["glide"], theme)
            self.assertNotIn("3680", controls_by_id(self.rendered[theme]["home"]), theme)

    def test_the_hero_layout_follows_the_focus_not_the_last_focused_hub(self):
        # hub.focus keeps its last value ("0") when the focus moves back up to the section bar, so
        # "is it set" must not decide the layout: the hero stayed and the pills ran into the top bar
        home = self.cinema["home"]
        self.assertNotIn("String.IsEmpty(Window.Property(hub.focus))", home)
        off_sections = "!String.IsEmpty(Window(10000).Property(script.plex.off.sections))"
        self.assertIn("<visible>{0} + String.IsEmpty(Window.Property(search.dialog))</visible>".format(off_sections),
                      home)
        self.assertIn('condition="{0}" reversible="true">\n        <effect type="slide" end="0,320"'
                      .format(off_sections), home.replace("\r", ""))

    def test_the_section_bar_stays_below_the_top_bar_while_that_has_the_focus(self):
        root = ET.fromstring(self.cinema["home"])
        bar = [el for el in root.iter("control")
               if el.get("type") == "group" and any(c.get("id") == "3680" for c in el.findall("control"))]
        self.assertEqual(1, len(bar))
        slides = [a for a in bar[0].findall("animation") if a.get("effect") == "slide"]
        self.assertEqual(1, len(slides))
        self.assertIn("off.sections", slides[0].get("condition"))
        self.assertIn("!ControlGroup(200).HasFocus(0)", slides[0].get("condition"))

    def test_the_hero_reads_the_focused_items_properties(self):
        home = self.cinema["home"]
        for prop in ("focused.title", "focused.subtitle", "focused.meta", "focused.summary", "focused.logo"):
            self.assertIn("Window.Property({0})".format(prop), home)
        # logo and written title never show together
        self.assertIn("<visible>String.IsEmpty(Window.Property(focused.logo))</visible>", home)
        self.assertIn("<visible>!String.IsEmpty(Window.Property(focused.logo))</visible>", home)

    def test_hub_items_use_the_themes_progress_bar(self):
        self.assertIn("FFCC7B19", self.rendered["modern"]["home"].split('<control type="list" id="400">')[1]
                      .split('<control type="list" id="401">')[0])
        # the default strip is orange and as wide as the artwork; Cinema's is white and inset
        hub_list = self.cinema["home"].split('<control type="list" id="400">')[1].split('<control type="list" id="401">')[0]
        self.assertNotIn("FFCC7B19", hub_list)
        self.assertIn("<width>216</width>", hub_list)  # 244 - 2 * 14

    def test_the_watched_indicator_follows_the_rounded_corner(self):
        """Rendered with the indicator style most people have; the bare default style draws no backing."""
        context = copy.deepcopy(TEMPLATE_CONTEXTS)
        context["indicators"]["START"] = {"INHERIT": "modern_2024", "style": "modern_2024"}
        for theme, texture in (("cinema", "script.plex/cinema/tabs/r"),
                               ("modern", "script.plex/white-square-bl-rounded_w.png")):
            rendered = render_theme(make_engine(self.mktemp(), context=context), theme)
            for name in ("posters", "pre_play", "home"):
                self.assertIn(texture, rendered[name], "{0}/{1}".format(theme, name))


class DetailProgressLineTest(RenderedThemesTestCase):
    """Control 250: Python sets its width to the watched share of the screen's width."""

    def line(self, theme, window):
        root = ET.fromstring(self.rendered[theme][window])
        parents = {child: parent for parent in root.iter() for child in parent}
        control = next(el for el in root.iter("control") if el.get("id") == "250")
        return control, parents[control]

    def test_plain_themes_keep_the_full_width_line(self):
        for theme in PLAIN_THEMES:
            for window in ("pre_play", "seasons", "episodes"):
                control, parent = self.line(theme, window)
                self.assertEqual(("-1", "FFCC7B19"), (control.findtext("posx"), control.findtext("colordiffuse")))
                # no scaling group around it
                self.assertFalse([a for a in parent.findall("animation") if 'condition="true"' in ET.tostring(a).decode()],
                                 "{0}/{1}".format(theme, window))

    def test_cinema_scales_it_to_the_artworks_width(self):
        for window, art_width in (("pre_play", 347), ("seasons", 347), ("episodes", 656)):
            data = theme_data("cinema")[window]
            control, parent = self.line("cinema", window)
            # starts at the artwork's left edge...
            self.assertEqual(str(data["layout"]["art_x"]), control.findtext("posx"), window)
            # ...and a fully watched item (width = the screen's 1920) ends at its right edge
            zoom = parent.find("animation")
            self.assertEqual("zoom", zoom.get("effect"), window)
            self.assertEqual(zoom.get("start"), zoom.get("end"))
            scale = float(zoom.get("start").split(",")[0])
            self.assertAlmostEqual(art_width, 1920 * scale / 100.0, delta=1.0, msg=window)
            # scaled from its own left edge, so it doesn't move
            self.assertEqual(control.findtext("posx"), zoom.get("center").split(",")[0], window)


class PlayerSeekBarTest(RenderedThemesTestCase):
    COLOURS = {"206": "buffer", "201": "selection", "200": "position"}

    def colours(self, theme):
        controls = controls_by_id(self.rendered[theme]["seek_dialog"])
        return {name: controls[control_id].findtext("colordiffuse") for control_id, name in self.COLOURS.items()}

    def test_plain_themes_keep_the_orange_bar(self):
        for theme in PLAIN_THEMES:
            self.assertEqual({"buffer": "EE4E4842", "selection": "FFAC5B00", "position": "FFE5A00D"},
                             self.colours(theme), theme)

    def test_cinemas_bar_is_white_on_a_dimmer_track(self):
        colours = self.colours("cinema")
        self.assertEqual("FFFFFFFF", colours["position"])
        # the same white throughout, told apart by opacity alone: buffered < being chosen < played
        self.assertEqual({"FFFFFF"}, {value[2:] for value in colours.values()})
        self.assertLess(int(colours["buffer"][:2], 16), int(colours["selection"][:2], 16))
        self.assertLess(int(colours["selection"][:2], 16), int(colours["position"][:2], 16))


class PlayerTimelineHandleTest(RenderedThemesTestCase):
    BARS = ("200", "201")  # seek position, played part

    def test_plain_themes_keep_the_plain_line(self):
        for theme in PLAIN_THEMES:
            controls = controls_by_id(self.rendered[theme]["seek_dialog"])
            for bar in self.BARS:
                self.assertEqual("script.plex/white-square.png", controls[bar].findtext("texture"), (theme, bar))
                self.assertEqual(("2", "6"), (controls[bar].findtext("posy"), controls[bar].findtext("height")))

    def test_cinemas_line_ends_in_a_handle_that_keeps_its_shape(self):
        handle = theme_data("cinema")["player"]["seek_bar"]["handle"]
        controls = controls_by_id(self.rendered["cinema"]["seek_dialog"])
        for bar in self.BARS:
            texture = controls[bar].find("texture")
            self.assertEqual(handle["texture"], texture.text, bar)
            self.assertEqual(handle["border"], texture.get("border"), bar)
            # taller than the 6 px line and centred on it: 2 + 6 / 2 == y + height / 2
            self.assertEqual(5, handle["y"] + handle["height"] // 2)
            # Python still only sets the width
            self.assertEqual("1", controls[bar].findtext("width"), bar)


class PlayerSkipButtonsTest(RenderedThemesTestCase):
    BACK, FORWARD = "405", "408"

    def test_plain_themes_keep_their_own_icon(self):
        for theme in PLAIN_THEMES:
            data = theme_data(theme)
            base = data["assets"]["buttons"]["base"]
            self.assertEqual(base + "skip-forward" + data["assets"]["buttons"]["focusSuffix"] + ".png",
                             data["player"]["skip_icon"]["focus"], theme)
            self.assertEqual(base + "skip-forward.png", data["player"]["skip_icon"]["nofocus"], theme)

    def test_cinema_uses_the_circular_arrow_mirrored_for_back(self):
        controls = controls_by_id(self.rendered["cinema"]["seek_dialog"])
        for control_id in (self.BACK, self.FORWARD):
            for tag in ("texturefocus", "texturenofocus"):
                self.assertEqual("script.plex/cinema/skip.png", controls[control_id].findtext(tag))
        self.assertEqual("true", controls[self.BACK].find("texturenofocus").get("flipx"))
        self.assertIsNone(controls[self.FORWARD].find("texturenofocus").get("flipx"))

    def test_the_buttons_sit_between_the_chapter_buttons_and_play(self):
        """previous, back, play/pause, stop, forward, next - in every theme."""
        for theme in THEMES:
            overlay = self.rendered[theme]["seek_dialog"]
            order = [overlay.index('id="{0}"'.format(i)) for i in ("404", "405", "406", "407", "408", "409")]
            self.assertEqual(sorted(order), order, theme)


class PlayerSeekBarPlacementTest(RenderedThemesTestCase):
    def bar_group(self, theme):
        root = ET.fromstring(self.rendered[theme]["seek_dialog"])
        parents = {child: parent for parent in root.iter() for child in parent}
        return parents[next(el for el in root.iter("control") if el.get("id") == "200")]

    def test_plain_themes_keep_the_bar_edge_to_edge(self):
        for theme in PLAIN_THEMES:
            group = self.bar_group(theme)
            self.assertEqual("0", group.findtext("posx"), theme)
            self.assertEqual("1920", group.find("control").findtext("width"), theme)

    def test_cinemas_bar_has_the_screens_side_margins(self):
        bar = theme_data("cinema")["player"]["seek_bar"]
        group = self.bar_group("cinema")
        self.assertEqual(str(bar["x"]), group.findtext("posx"))
        self.assertEqual(str(bar["width"]), group.find("control").findtext("width"))
        self.assertEqual(1920, bar["x"] * 2 + bar["width"])

    def test_only_cinema_labels_the_skip_buttons(self):
        for theme in PLAIN_THEMES:
            self.assertNotIn("skip.next.", self.rendered[theme]["seek_dialog"], theme)
        controls = controls_by_id(self.rendered["cinema"]["seek_dialog"])
        self.assertEqual("$INFO[Window.Property(skip.next.back)]", controls["405"].findtext("label"))
        self.assertEqual("$INFO[Window.Property(skip.next.forward)]", controls["408"].findtext("label"))


class PlayerBandsTest(RenderedThemesTestCase):
    def test_plain_themes_keep_the_flat_bands(self):
        for theme in PLAIN_THEMES:
            overlay = self.rendered[theme]["seek_dialog"]
            self.assertNotIn("flipy", overlay.split('id="802"')[1].split('id="206"')[0], theme)
            self.assertNotIn("fade-bottom", overlay, theme)

    def test_cinema_fades_them_out_towards_the_picture(self):
        bands = self.rendered["cinema"]["seek_dialog"].split('id="802"')[1].split('id="206"')[0]
        self.assertEqual(2, bands.count("script.plex/cinema/fade-bottom.png"))
        # the top one mirrored, so both are darkest at the screen's edge
        self.assertEqual(1, bands.count('flipy="true"'))


class LibraryTitleTest(KodiTestCase):
    def test_python_leaves_the_case_to_the_template(self):
        """The library screen's heading is capitalised by the theme's label markup, not by .upper()."""
        with open(os.path.join(REPO_ROOT, "lib", "windows", "library.py"), "r", encoding="utf-8") as fp:
            source = fp.read()
        self.assertIn("self.setProperty('screen.title', self.section.title)", source)
        with open(os.path.join(TEMPLATE_DIR, "library.xml.tpl"), "r", encoding="utf-8") as fp:
            self.assertIn("{{ theme.labels.caps.open }}$INFO[Window.Property(screen.title)]{{ theme.labels.caps.close }}",
                          fp.read())


class ThemeColoursTest(RenderedThemesTestCase):
    FOCUS, SELECTED = "FFE5A00D", "FFCC7B19"

    def test_plain_themes_keep_plex_orange_for_focus_and_selection(self):
        for theme in PLAIN_THEMES:
            colours = theme_data(theme)["colors"]
            self.assertEqual((self.FOCUS, self.SELECTED), (colours["focus"], colours["selected"]), theme)
            self.assertIn('colordiffuse="{0}"'.format(self.FOCUS), self.rendered[theme]["settings"], theme)

    def test_cinema_draws_no_orange_fill_anywhere(self):
        for name, xml in self.rendered["cinema"].items():
            for colour in (self.FOCUS, self.SELECTED):
                self.assertNotIn('colordiffuse="{0}"'.format(colour), xml, name)
                self.assertNotIn("<colordiffuse>{0}</colordiffuse>".format(colour), xml, name)

    def test_cinema_has_no_orange_text_either(self):
        for name, xml in self.rendered["cinema"].items():
            for colour in ("E5A00D", "CC7B19", "AC5B00"):
                self.assertNotIn(colour, xml, name)

    def test_plain_themes_keep_their_orange_text(self):
        for theme in PLAIN_THEMES:
            self.assertIn("<textcolor>FFE5A00D</textcolor>", self.rendered[theme]["episodes"], theme)
            self.assertIn("<textcolor>FFCC7B19</textcolor>", self.rendered[theme]["episodes"], theme)
            self.assertIn('colordiffuse="F3E5A00D"', self.rendered[theme]["dropdown_header"], theme)

    def test_the_text_cursor_takes_the_themes_colour(self):
        from lib.windows import kodigui
        edit = kodigui.SafeControlEdit.__new__(kodigui.SafeControlEdit)
        with mock.patch.object(util, "themeValue", lambda path, default=None: "FFFFFFFF"):
            self.assertEqual("[COLOR FFFFFFFF]|[/COLOR]", edit.CURSOR)
        with mock.patch.object(util, "themeValue", lambda path, default=None: None):
            self.assertEqual("[COLOR FFCC7B19]|[/COLOR]", edit.CURSOR)

    def test_cinemas_selection_is_a_dimmer_white_than_its_focus(self):
        colours = theme_data("cinema")["colors"]
        self.assertEqual("FFFFFFFF", colours["focus"])
        self.assertEqual("FFFFFF", colours["selected"][2:])
        self.assertLess(int(colours["selected"][:2], 16), 0xFF)
        # dark text sits on both, so the selection must stay light enough to read it
        self.assertGreaterEqual(int(colours["selected"][:2], 16), 0x99)

    def test_cinema_has_no_orange_fallback_backdrop(self):
        for name, xml in self.rendered["cinema"].items():
            self.assertNotIn(">script.plex/home/background-fallback.png<", xml, name)


class ArtistScreenTest(RenderedThemesTestCase):
    def test_plain_themes_keep_the_cover_on_the_left(self):
        for theme in PLAIN_THEMES:
            data = theme_data(theme)["artist"]
            self.assertLess(data["layout"]["art_x"], data["layout"]["info_x"], theme)
            buttons = controls_by_id(self.rendered[theme]["artist"])["300"]
            self.assertEqual(("594", "center"), (buttons.findtext("posx"), buttons.findtext("align")), theme)
            self.assertEqual({"width": 174, "height": 139}, dict(data["buttons"]), theme)

    def test_cinemas_buttons_sit_where_the_film_screens_buttons_sit(self):
        """Same x, same size, and the same height on screen: the two page groups start 20 apart."""
        film = controls_by_id(self.rendered["cinema"]["pre_play"])
        artist = controls_by_id(self.rendered["cinema"]["artist"])
        self.assertEqual(film["300"].findtext("posx"), artist["300"].findtext("posx"))
        self.assertEqual("left", artist["300"].findtext("align"))
        film_y = int(film["50"].findtext("posy")) + int(film["300"].findtext("posy"))
        artist_y = int(artist["50"].findtext("posy")) + int(artist["300"].findtext("posy"))
        self.assertEqual(film_y, artist_y)
        self.assertEqual(theme_data("cinema")["pre_play"]["buttons"], theme_data("cinema")["artist"]["buttons"])

    def test_cinemas_cover_is_on_the_right_and_rounded(self):
        layout = theme_data("cinema")["artist"]["layout"]
        # the header group starts at the screen's left margin (60) and the cover is 519 wide
        self.assertEqual(1860, 60 + layout["art_x"] + 519)
        self.assertIn("script.plex/cinema/mask-cover.png", self.rendered["cinema"]["artist"])
        self.assertIn("script.plex/cinema/mask-cover.png", self.rendered["cinema"]["album"])
        for theme in PLAIN_THEMES:
            self.assertNotIn("mask-cover", self.rendered[theme]["album"], theme)


class ThemeKeyNamesTest(KodiTestCase):
    def test_no_theme_key_is_named_like_a_dict_method(self):
        """
        Templates resolve theme.a.b by attribute first, so a key called "keys", "items", "values", "get"...
        yields the dict's method instead of the theme's value and renders as nothing.
        """
        clashes = []

        def walk(node, path):
            for key, value in node.items():
                if hasattr(dict, key):
                    clashes.append(".".join(path + [key]))
                if isinstance(value, dict):
                    walk(value, path + [key])

        for theme in THEMES:
            walk(theme_data(theme), [theme])
        self.assertEqual([], clashes)


class SearchKeyboardTest(RenderedThemesTestCase):
    def test_plain_themes_keep_the_square_key_tiles(self):
        for theme in PLAIN_THEMES:
            search = self.rendered[theme]["search"]
            self.assertEqual(31, search.count('<texture colordiffuse="FF1F1F1F">script.plex/white-square.png</texture>'))
            # the text field, the editing keys and the selected type tab are flat as well
            self.assertNotIn('border="10">script.plex/white-square-rounded.png', search)

    def test_cinemas_keys_are_bare_with_a_white_tile_under_the_focus(self):
        search = self.rendered["cinema"]["search"]
        self.assertNotIn('colordiffuse="FF1F1F1F"', search)
        # the key tiles are still there (Python doesn't care, the layout does) but fully transparent
        # 31 letter and type tiles, 10 digit tiles and the field's
        self.assertEqual(42, search.count('<texture colordiffuse="00FFFFFF" border="29">script.plex/cinema/pill.png</texture>'))
        # Delete, Space and Clear keep a faint pill
        self.assertEqual(3, search.count('<texture colordiffuse="1FFFFFFF" border="29">script.plex/cinema/pill.png</texture>'))
        self.assertNotIn('colordiffuse="FFE5A00D" border="50"', search)
        self.assertEqual(39, search.count('<texturefocus colordiffuse="FFFFFFFF" border="50">'))

    def test_cinema_covers_what_is_behind_the_search_screen(self):
        search = self.rendered["cinema"]["search"]
        first_image = ET.fromstring(search).find("controls").find("control").find("control")
        self.assertEqual(("1920", "1080"), (first_image.findtext("width"), first_image.findtext("height")))
        for theme in PLAIN_THEMES:
            first_image = ET.fromstring(self.rendered[theme]["search"]).find("controls").find("control").find("control")
            self.assertEqual("564", first_image.findtext("width"), theme)

    def test_cinema_shows_the_query_as_a_heading_above_the_results(self):
        data = theme_data("cinema")["search"]
        controls = controls_by_id(self.rendered["cinema"]["search"])
        results = controls["3000"]
        # the field starts where the result rows' headings start (the rows are inset by 60)...
        self.assertEqual(int(results.findtext("posx")) + 60, data["entry"]["x"])
        # ...and ends above them
        self.assertLessEqual(data["entry"]["y"] + data["entry"]["height"], data["results_y"])
        self.assertEqual("font52_title", controls["650"].findtext("font"))
        self.assertEqual("font52_title", controls["651"].findtext("font"))

    def test_no_theme_value_is_an_all_zero_colour(self):
        """Kodi reads colordiffuse 00000000 as "no colour" and draws the texture untinted - white, for our tiles."""
        zeros = []

        def walk(node, path):
            for key, value in node.items():
                if isinstance(value, dict):
                    walk(value, path + [key])
                elif value == "00000000":
                    zeros.append(".".join(path + [key]))

        for theme in THEMES:
            walk(theme_data(theme), [theme])
        self.assertEqual([], zeros)

    def test_the_tile_border_fits_the_lowest_tile(self):
        tiles = theme_data("cinema")["search"]["key_tiles"]
        self.assertLess(tiles["border"] * 2, 60)

    def test_only_cinema_shows_the_section_bar_and_the_server_line(self):
        for theme in PLAIN_THEMES:
            search = self.rendered[theme]["search"]
            self.assertNotIn('id="3900"', search, theme)
            self.assertNotIn("search.scope", search, theme)
            self.assertNotIn("<onright>3900</onright>", search, theme)
        controls = controls_by_id(self.rendered["cinema"]["search"])
        self.assertIn("search.scope", self.rendered["cinema"]["search"])
        # one button per slot the dialog fills, with the ids it listens to
        from lib.windows.search import SearchDialog
        for i in range(SearchDialog.SECTION_BAR_MAX):
            button = controls[str(SearchDialog.SECTION_BAR_FIRST_ID + i)]
            self.assertEqual("$INFO[Window.Property(section.bar.{0})]".format(i), button.findtext("label"))
        self.assertNotIn(str(SearchDialog.SECTION_BAR_FIRST_ID + SearchDialog.SECTION_BAR_MAX), controls)
        # reachable from the search button, and leading back down to the keyboard side
        self.assertEqual("3900", controls["999"].findtext("onright"))
        self.assertEqual(("999", "900"), (controls["3900"].findtext("onleft"), controls["3900"].findtext("ondown")))

    def test_cinemas_search_stacks_bar_heading_server_line_and_results(self):
        data = theme_data("cinema")["search"]
        bar_bottom = data["section_bar"]["y"] + 64
        self.assertLessEqual(bar_bottom, data["entry"]["y"])
        self.assertLessEqual(data["entry"]["y"] + data["entry"]["height"], data["scope_line"]["y"] + 8)
        self.assertLessEqual(data["scope_line"]["y"] + 34, data["results_y"])

    def test_plain_themes_keep_the_field_above_the_keyboard(self):
        for theme in PLAIN_THEMES:
            controls = controls_by_id(self.rendered[theme]["search"])
            self.assertEqual(("459", "font13"), (controls["650"].findtext("width"), controls["650"].findtext("font")))
            self.assertEqual("20", controls["3000"].findtext("posy"))

    def test_only_cinema_counts_the_results_of_a_row(self):
        self.assertIn("$INFO[Container(2100).NumItems]", self.rendered["cinema"]["search"])
        for theme in PLAIN_THEMES:
            self.assertNotIn("NumItems][/COLOR]", self.rendered[theme]["search"], theme)


class ThemeValueTest(KodiTestCase):
    """util.themeValue: what Python reads when it has to agree with what the templates draw."""

    def setUp(self):
        super(ThemeValueTest, self).setUp()
        self._theme = shared_engine.theme
        shared_engine.theme = theme_data("cinema")

    def tearDown(self):
        shared_engine.theme = self._theme
        super(ThemeValueTest, self).tearDown()

    def test_a_dotted_path_is_followed(self):
        self.assertEqual(600, util.themeValue("clear_logo.width"))
        self.assertEqual(22, util.themeValue("pre_play.layout.buttons_x"))

    def test_an_unknown_path_yields_the_default(self):
        self.assertIsNone(util.themeValue("no.such.value"))
        self.assertEqual(5, util.themeValue("clear_logo.depth", 5))
        self.assertEqual(5, util.themeValue("clear_logo.width.deeper", 5))

    def test_a_value_the_theme_leaves_empty_yields_the_default(self):
        shared_engine.theme = theme_data("base")
        self.assertEqual("fallback", util.themeValue("template_dir", "fallback"))

    def test_before_the_templates_are_set_up_the_default_is_used(self):
        shared_engine.theme = None
        self.assertEqual(560, util.themeValue("clear_logo.width", 560))
