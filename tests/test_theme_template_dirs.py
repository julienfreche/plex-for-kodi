# coding=utf-8
"""
A theme can name a directory of templates of its own - lib/templating/core.py.

"template_dir" in a theme's values points below templates/themes/. Templates and includes found there replace
the default ones of the same name; a theme's template reaches the one it replaces through the parent directory
({% extends "templates/script-plex-home.xml.tpl" %}). A theme without the value renders from the same search
path as before.
"""

from __future__ import absolute_import

import os

from .base import KodiTestCase, TEMPLATE_DIR, make_engine


class ThemeTemplateDirTest(KodiTestCase):
    def test_a_themes_directory_is_searched_before_the_default_templates(self):
        engine = make_engine(self.mktemp())
        paths = engine.get_template_paths("example")
        theme_dir = os.path.join(TEMPLATE_DIR, "themes", "example")
        self.assertIn(theme_dir, paths)
        self.assertLess(paths.index(theme_dir), paths.index(TEMPLATE_DIR))
        # the user's own templates still win over a theme's
        self.assertLess(paths.index(engine.custom_template_dir), paths.index(theme_dir))

    def test_without_one_the_search_path_is_the_old_one(self):
        engine = make_engine(self.mktemp())
        self.assertEqual([engine.custom_template_dir, TEMPLATE_DIR, os.path.dirname(TEMPLATE_DIR)],
                         engine.get_template_paths())
        self.assertEqual(engine.get_template_paths(), engine.get_template_paths(None))

    def test_the_default_templates_stay_reachable_for_a_theme_to_extend(self):
        """
        A theme's template has the same name as the one it replaces, so it reaches the original through the
        parent directory: {% extends "templates/script-plex-home.xml.tpl" %}.
        """
        engine = make_engine(self.mktemp())
        self.assertEqual(os.path.dirname(TEMPLATE_DIR), engine.get_template_paths("example")[-1])
        self.assertEqual("templates", os.path.basename(TEMPLATE_DIR))
