# coding=utf-8

TEMPLATE_CONTEXTS = {
    "core": {
        "resolution": (1920, 1080),
        "needs_scaling": False,
        "hub_count": 8,  # Default number of hub rows on home screen
        "search_hub_count": 12,  # Fixed search result rows; must match SearchDialog.SEARCH_HUB_COUNT
    },
    "indicators": {
        "base": {
            "use_scaling": False,
            "show": True,
            "scale": {

            }
        },
        "none": {
            "INHERIT": "base",
            "use_unwatched": True,
            "show": False
        },
        "classic": {
            "INHERIT": "base",
            "use_unwatched": True,
            "hide_aw_bg": None,
            "watched_bg": None,
            "unwatched_count_bg": "FFCC7B19",
            "textcolor": "FF000000",
            "assets": {
                "unwatched": "unwatched.png"
            }
        },
        "modern": {
            "INHERIT": "base",
            "use_scaling": True,
            "scale": {
                "tiny": 0.75,
                "small": 1.0,
                "medium": 1.175,
                "large": 1.3
            },
            "use_unwatched": False,
            "hide_aw_bg": False,
            "watched_bg": "CC000000",
            "unwatched_count_bg": "CC000000",
            "textcolor": "FFFFFFFF",
            "assets": {
                "watched": "watched.png"
            }
        },
        "modern_2024": {
            "INHERIT": "modern",
            "assets": {
                "watched": "watched_2024.png"
            }
        }
    },
    "themes": {
        "base": {
            # name of a directory below templates/themes/ whose templates and includes replace the default ones
            "template_dir": None,

            # general config
            "assets": {
                "buttons": {
                    "base": "script.plex/buttons/",
                    "focusSuffix": "-focus",
                }
            },
            "buttons": {
                "useFocusColor": True,
                "useNoFocusColor": True,
                "zoomPlayButton": False,
                "focusColor": None,
                "noFocusColor": None,
                # the Play button of the detail screens as a labelled pill instead of an icon. posx and gap_after
                # place it among the icon buttons, whose images carry their own padding; each screen's
                # buttons.pill_y centres it on the icons' row.
                "play_pill": {
                    "show": False,
                    "focus": None,
                    "nofocus": None,
                    "border": "46,31,32,31",
                    "height": 64,
                    "min": 140,
                    "max": 360,
                    "text_offset": 54,
                    "color": "FFFFFFFF",
                    "focus_color": "FF1F1F1F",
                    "label": "$ADDON[script.plexmod 33020]",
                    "posx": 24,
                    "gap_after": 64,
                },
            },

            # the fill behind whatever has the focus, and the one marking what is selected or in progress
            # while the focus is elsewhere (the text on both is dark)
            "colors": {
                "focus": "FFE5A00D",
                "selected": "FFCC7B19",
                # text: tags and labels that stand out, and the selected item's label while the focus is elsewhere
                "accent_text": "FFE5A00D",
                "selected_text": "FFCC7B19",
                # the focused row of a menu with a header, the scrollbar of the user menu, the music seek bar
                "menu_focus": "F3E5A00D",
                "scrollbar_focus": "20E5A00D",
                "music_progress": "FFAC5B00",
            },
            # the three dots shown while something loads: the image behind their mask, and whether it pulses
            # (for a still image; the default is an animation)
            "busy": {
                "texture": "script.plex/busy.gif",
                "pulse": False,
            },
            # the backdrop of screens that have no artwork of their own
            "background": {
                "fallback": "script.plex/home/background-fallback.png",
                # an opaque grey texture multiplied into the backdrop (a scrim without a layer of its own)
                "diffuse": None,
                # the black image below the backdrop; a theme whose backdrop always covers the screen can drop it
                "black_base": True,
                # keep the previous backdrop drawn under the one fading in; without it the fade dips slightly
                # darker half-way, and costs one screen-sized layer less
                "previous_layer": True,
                # milliseconds the focus has to rest on an item before the backdrop follows it (0: at once)
                "delay": 0,
            },

            # Kodi label markup wrapped around headings and badges that are set in capitals
            "labels": {
                "caps": {
                    "open": "[UPPERCASE]",
                    "close": "[/UPPERCASE]",
                }
            },

            # size of the box a title logo is fitted into on the detail screens, and the narrowest logo
            # (width/height) shown there; anything squarer falls back to the written title.
            # top is the box's offset from the title row, whose baseline is 68 below it
            "clear_logo": {
                "top": 0,
                "width": 560,
                "height": 68,
                "min_ratio": 2.5,
            },

            # texture behind the watched tick and the unwatched count, which sit in the artwork's top right corner
            "indicators": {
                "background": "script.plex/white-square-bl-rounded_w.png",
                # corner tabs that follow the radius of the artwork they sit on (filters.tab_radius); empty:
                # the background above, stretched
                "tab": {},
            },

            # colours of the player's seek bar: what is buffered, the position being chosen while seeking
            # and the playback position
            "player": {
                # icon of the skip forward button; the skip back button mirrors it
                "skip_icon": {
                    "focus": "script.plex/buttons/skip-forward-focus.png",
                    "nofocus": "script.plex/buttons/skip-forward.png",
                },
                # the bands behind the title at the top and the times at the bottom of the overlay;
                # flip_top mirrors the texture for the top band (for a fade that should be darkest at the edge)
                "bands": {
                    "texture": "script.plex/white-square.png",
                    "color": "A0000000",
                    "flip_top": False,
                },
                # write the size of the next jump ("30s") under the skip buttons
                "skip_label": False,
                # x and width place the bar; Python positions the time bubble, the preview and the chapter
                # strip from the same two values
                "seek_bar": {
                    "x": 0,
                    "width": 1920,
                    "buffer": "EE4E4842",
                    "selection": "FFAC5B00",
                    "position": "FFE5A00D",
                    # a 9-slice texture for the played part and the seek position in place of the plain 6 px
                    # line, e.g. a line ending in a round handle; y is relative to the bar's group
                    "handle": {
                        "texture": None,
                        "y": -4,
                        "height": 18,
                        "border": "2,0,18,0",
                    },
                }
            },

            # the on-screen keyboard of the search screen: the tile behind each key (9-slice when border is
            # set), its colour for letters and the darker one for digits and editing keys.
            # (not "keys": templates resolve theme.search.keys to the dict method of that name)
            "search": {
                # a colour covering whatever is behind the search screen, or None to leave it showing through
                "backdrop": None,
                # the column listing earlier searches
                "history_panel": "FF2D2D2D",
                # the keyboard's side panel: behind the heading, behind the keys and below them
                "panel": {
                    "top": "4C000000",
                    "body": "FF2D2D2D",
                    "bottom": "66000000",
                },
                "key_tiles": {
                    "texture": "script.plex/white-square.png",
                    "border": None,
                    "color": "FF1F1F1F",
                    "alt_color": "FF000000",
                    # Delete, Space and Clear
                    "action_color": "FF000000",
                    # the tile of the selected media type, and the tile under the focused key
                    "selected_color": "FFCC7B19",
                    "focus_color": "FFE5A00D",
                },
                # the field showing what has been typed
                "entry": {
                    "x": 60,
                    "y": 276,
                    "width": 459,
                    "height": 60,
                    "text_width": 399,
                    "font": "font13",
                    "color": "FF000000",
                },
                # top of the result rows
                "results_y": 20,
                # show the number of results after each row's heading
                "row_counts": False,
                # a row of buttons for the home screen's sections, off by default
                "section_bar": {
                    "show": False,
                    "x": 60,
                    "y": 40,
                    "width": 1800,
                    "texture": "script.plex/white-square-rounded.png",
                },
                # a line saying which server is being searched, off by default
                "scope_line": {
                    "show": False,
                    "x": 90,
                    "y": 340,
                },
            },

            # specific interface config
            "home": {
                # publish the focused hub item as window properties (focused.title, .subtitle, .meta, .summary,
                # .logo) for a template that describes it outside of its hub. Costs a request per new item for
                # the logo, so it is off unless a theme shows them.
                "focused_item": False,
                # a section bar laid out by Python (lib/windows/sectionbar.py) whose selection marker glides
                # between sections. Needs a template providing the controls; see the Cinema home template.
                "section_bar": {
                    "glide": False,
                    "x": 60,            # of the bar, in window coordinates
                    "width": 1800,
                    "padding": 30,      # each side of a label
                    "max_sections": 24, # sections drawn; the list itself can hold more
                    "gap": 8,
                    "min": 128,
                    "max": 420,
                    "cap": 32,          # width of the marker's round ends, half its height
                    "body": 100,        # width of the marker's stretchable middle as drawn in the template
                    # the focused marker's middle is this many overlapping flat pieces, each as wide as the
                    # narrowest slot without its caps (min - 2 * cap): together they have to span the widest
                    "pieces": 6,
                },
                "refresh_button": {
                    "show": False,
                    "icon": "script.plex/user_select/refresh.png",
                },
            },
            "hubs": {
                # the ring around the focused cast or crew photo
                "role_focus": "script.plex/buttons/role-selected.png",
                # an opaque texture drawn below each artwork in place of the item type's placeholder icon. Under
                # masked (rounded) artwork it keeps the GPU from shading the backdrop behind every card.
                "placeholder": None,
                # optional diffuse textures rounding (or otherwise shaping) the artwork of hub items, per item shape
                "masks": {
                    "poster": None,
                    "square": None,
                    "ar16x9": None,
                    # the large square cover of the artist and album screens
                    "cover": None,
                },
                # 9-slice texture drawn around the focused hub item
                "focus_frame": {
                    "texture": "script.plex/home/selected.png",
                    "border": 10,
                }
            },
            "episodes": {
                # the line showing how far the item has been watched. Python sets its width as a share of the
                # screen's width; scale (a percentage) shrinks that to the width the theme wants
                "progress": {
                    "x": -1,
                    "y": 557,
                    "height": 8,
                    "color": "FFCC7B19",
                    "scale": None,
                },
                # horizontal positions of the header's columns: the episode's artwork (656 wide, art_right is
                # its right edge), the text column next to it, and what is pinned to their corners
                "layout": {
                    "art_x": 60,
                    "art_right": 716,
                    "badge_x": 416,
                    "info_x": 776,
                    "stars_x": 1726,
                    "ratings_x": 1560,
                    "summary_height": 172,
                    "buttons_x": 30,
                    "buttons_align": "center",
                },
                "use_button_bg": False,
                "button_bg_color": None,
                "buttongroup": {
                    "posy": None,
                    "itemgap": -50,
                },
                # this button group will only exist when multiple media files for an episode exist, it adds another button
                "buttongroup_1300": {
                    "posy": None,
                    "itemgap": -50,
                },
                # applies to the main buttons
                "buttons": {
                    "width": None,
                    "height": None,
                }
            },
            # the artist screen's header: cover (519 wide), text column and buttons, relative to the screen's
            # left margin except for the buttons
            "artist": {
                "layout": {
                    "art_x": 0,
                    "info_x": 579,
                    "buttons_x": 594,
                    "buttons_y": 418,
                    "buttons_align": "center",
                },
                "buttons": {
                    "width": 174,
                    "height": 139,
                },
            },
            "seasons": {
                # the line showing how far the item has been watched. Python sets its width as a share of the
                # screen's width; scale (a percentage) shrinks that to the width the theme wants
                "progress": {
                    "x": -1,
                    "y": 557,
                    "height": 8,
                    "color": "FFCC7B19",
                    "scale": None,
                },
                # see pre_play.layout
                "layout": {
                    "art_x": 60,
                    "art_right": 407,
                    "info_x": 466,
                    "ratings_x": 1560,
                    "buttons_x": 440,
                    "buttons_y": 445,
                },
                "buttongroup": {
                    "itemgap": -20
                },
                "buttons": {
                    "width": None,
                    "height": None,
                }
            },
            "pre_play": {
                # the line showing how far the item has been watched. Python sets its width as a share of the
                # screen's width; scale (a percentage) shrinks that to the width the theme wants
                "progress": {
                    "x": -1,
                    "y": 557,
                    "height": 8,
                    "color": "FFCC7B19",
                    "scale": None,
                },
                # horizontal positions of the header's columns: the poster (347 wide, art_right is its right
                # edge), the text column next to it, and what is pinned to their corners
                "layout": {
                    "art_x": 60,
                    "art_right": 407,
                    "badge_x": 107,
                    "info_x": 466,
                    "ratings_x": 1426,
                    "buttons_x": 428,
                    "buttons_y": 410,
                },
                "buttongroup": {
                    "itemgap": -20
                },
                "buttons": {
                    "width": None,
                    "height": None,
                }
            }
        },
        "classic": {
            "INHERIT": "base",
            "episodes": {
                "buttongroup": {
                    "posy": 369
                },
                "buttongroup_1300": {
                    "posy": "388.5"
                },
                "buttons": {
                    "width": 176,
                    "height": 140
                },
                "buttons_1300": {
                    "width": 161,
                    "height": 125
                }
            },
            "seasons": {
                "buttons": {
                    "width": 126,
                    "height": 100,
                }
            },
            "pre_play": {
                "buttongroup": {
                    "itemgap": -50
                },
                "buttons": {
                    "width": 176,
                    "height": 140,
                }
            },
        },
        "modern": {
            "INHERIT": "base",
            "player": {
                "skip_icon": {
                    "focus": "script.plex/buttons/player/modern/skip-forward.png",
                    "nofocus": "script.plex/buttons/player/modern/skip-forward.png",
                },
            },
            "assets": {
                "buttons": {
                    "base": "script.plex/buttons/player/modern/",
                    "focusSuffix": "",
                }
            },
            "buttons": {
                "useFocusColor": False,
                "zoomPlayButton": True,
                "noFocusColor": "88FFFFFF"
            },
            "episodes": {
                "use_button_bg": True,
                "button_bg_color": "66000000",
                "buttongroup": {
                    "posy": 369,
                    "itemgap": -40,
                },
                "buttongroup_1300": {
                    "posy": 369,
                    "itemgap": -40,
                },
                "buttons": {
                    "width": 131,
                    "height": 104,
                },
                "buttons_1300": {
                    "width": 131,
                    "height": 104
                }
            },
            "seasons": {
                "buttongroup": {
                    "itemgap": -40
                },
                "buttons": {
                    "width": 152,
                    "height": 121,
                }
            },
            "pre_play": {
                "buttongroup": {
                    "itemgap": -40
                },
                "buttons": {
                    "width": 152,
                    "height": 121,
                }
            }
        },
        "modern-colored": {
            "INHERIT": "modern",
            "buttons": {
                "useFocusColor": True,
                "zoomPlayButton": False,
            }
        },
        "cinema": {
            "INHERIT": "modern",
            "template_dir": "cinema",
            "buttons": {
                # every action button keeps its size when focused
                "zoomPlayButton": False,
                "play_pill": {
                    "show": True,
                    "focus": "script.plex/cinema/play-pill-focus.png",
                    "nofocus": "script.plex/cinema/play-pill.png",
                },
            },
            "home": {
                "focused_item": True,
                "section_bar": {
                    "glide": True,
                },
                "refresh_button": {
                    "show": True,
                },
            },
            "colors": {
                "focus": "FFFFFFFF",
                "selected": "B3FFFFFF",
                "accent_text": "FFFFFFFF",
                "selected_text": "FFFFFFFF",
                "menu_focus": "F3FFFFFF",
                "scrollbar_focus": "33FFFFFF",
                "music_progress": "B3FFFFFF",
            },
            "busy": {
                "texture": "script.plex/white-square.png",
                "pulse": True,
            },
            "background": {
                "fallback": "script.plex/home/background-fallback_black.png",
                "diffuse": "script.plex/cinema/scrim.png",
                "black_base": False,
                "previous_layer": False,
                "delay": 300,
            },
            "indicators": {
                "background": "script.plex/cinema/indicator-bg.png",
                # tools/make_cinema_assets.py TAB_INNER / TAB_RADII; bleed: GUI pixels tighter than the artwork
                "tab": {
                    "path": "script.plex/cinema/tabs/r{0}.png",
                    "inner": 8,
                    "radii": (2, 24),
                    "step": 0.25,
                    "bleed": 1.5,
                    # the artwork's corner radius per GUI pixel of card width: the masks' radius / width
                    # (tools/make_cinema_assets.py ASSETS), per hubs.masks key
                    "radius": {"poster": 14.0 / 244, "ar16x9": 14.0 / 532, "square": 14.0 / 244},
                    # where the include is given the artwork (art=...), the tab takes the artwork's corner
                    # instead of sitting on it: the artwork is drawn with the notch mask, its corner again with
                    # the corner mask while no tab shows, and the tab is opaque, in this colour
                    "notch": {
                        "poster": "script.plex/cinema/mask-poster-notch.png",
                        "ar16x9": "script.plex/cinema/mask-16x9-notch.png",
                        "square": "script.plex/cinema/mask-square-notch.png",
                    },
                    "corner": {
                        "poster": "script.plex/cinema/mask-poster-corner.png",
                        "ar16x9": "script.plex/cinema/mask-16x9-corner.png",
                        "square": "script.plex/cinema/mask-square-corner.png",
                    },
                    "color": "FF161616",
                },
            },
            "player": {
                # a circular arrow: these buttons jump further with every press (Kodi's seek steps)
                "skip_icon": {
                    "focus": "script.plex/cinema/skip.png",
                    "nofocus": "script.plex/cinema/skip.png",
                },
                "bands": {
                    "texture": "script.plex/cinema/fade-bottom.png",
                    "color": "E6000000",
                    "flip_top": True,
                },
                "skip_label": True,
                "seek_bar": {
                    "x": 60,
                    "width": 1800,
                    "buffer": "40FFFFFF",
                    "selection": "99FFFFFF",
                    "position": "FFFFFFFF",
                    "handle": {
                        "texture": "script.plex/cinema/seek-handle.png",
                    },
                }
            },
            # a page of its own: bare keys on the left, what was typed as a heading above the result rows
            "search": {
                "backdrop": "FF101114",
                "history_panel": "FF181A1F",
                # not 00000000: Kodi reads an all-zero colour as "no colour" and draws the texture as it is
                "panel": {
                    "top": "01000000",
                    "body": "01000000",
                    "bottom": "01000000",
                },
                "key_tiles": {
                    "texture": "script.plex/cinema/pill.png",
                    # just under half the height of the lowest tile (60), or the slices overlap and leave a seam
                    "border": 29,
                    "color": "00FFFFFF",
                    "alt_color": "00FFFFFF",
                    "action_color": "1FFFFFFF",
                    "selected_color": "40FFFFFF",
                    "focus_color": "FFFFFFFF",
                },
                "entry": {
                    "x": 624,
                    "y": 116,
                    "width": 1200,
                    "height": 96,
                    "text_width": 1140,
                    "font": "font52_title",
                    "color": "00FFFFFF",
                },
                "results_y": 252,
                "row_counts": True,
                "section_bar": {
                    "show": True,
                    "texture": "script.plex/cinema/pill.png",
                },
                "scope_line": {
                    "show": True,
                    "x": 654,
                    "y": 208,
                },
            },
            "labels": {
                "caps": {
                    "open": "",
                    "close": "",
                }
            },
            "clear_logo": {
                "top": -50,
                "width": 600,
                "height": 118,
                "min_ratio": 1.6,
            },
            # text on the left, artwork on the right, and the buttons in the same place on every detail screen
            "pre_play": {
                "buttons": {
                    "pill_y": 28,
                },
                # a thin white bar under the artwork, as wide as the artwork when fully watched
                "progress": {
                    "x": 1513,
                    "y": 530,
                    "height": 6,
                    "color": "FFFFFFFF",
                    "scale": 18.07,
                },
                "layout": {
                    "art_x": 1513,
                    "art_right": 1860,
                    "badge_x": 1560,
                    "info_x": 60,
                    "ratings_x": 1006,
                    "buttons_x": 22,
                    "buttons_y": 440,
                },
            },
            "artist": {
                "layout": {
                    "art_x": 1281,
                    "info_x": 0,
                    "buttons_x": 22,
                    "buttons_y": 460,
                    "buttons_align": "left",
                },
                "buttons": {
                    "width": 152,
                    "height": 121,
                    "pill_y": 28,
                },
            },
            "seasons": {
                "buttons": {
                    "pill_y": 28,
                },
                # a thin white bar under the artwork, as wide as the artwork when fully watched
                "progress": {
                    "x": 1513,
                    "y": 530,
                    "height": 6,
                    "color": "FFFFFFFF",
                    "scale": 18.07,
                },
                "layout": {
                    "art_x": 1513,
                    "art_right": 1860,
                    "info_x": 60,
                    "ratings_x": 1140,
                    "buttons_x": 22,
                    "buttons_y": 440,
                },
            },
            "episodes": {
                # a thin white bar under the artwork, as wide as the artwork when fully watched
                "progress": {
                    "x": 1204,
                    "y": 381,
                    "height": 6,
                    "color": "FFFFFFFF",
                    "scale": 34.17,
                },
                "layout": {
                    "art_x": 1204,
                    "art_right": 1860,
                    "badge_x": 1560,
                    "info_x": 60,
                    "stars_x": 1010,
                    "ratings_x": 844,
                    "summary_height": 80,
                    "buttons_x": 22,
                    "buttons_align": "left",
                },
                "use_button_bg": False,
                "buttongroup": {
                    "posy": 440,
                },
                "buttongroup_1300": {
                    "posy": 440,
                },
                "buttons": {
                    "width": 152,
                    "height": 121,
                    "pill_y": 28,
                },
                "buttons_1300": {
                    "width": 152,
                    "height": 121,
                    "pill_y": 28,
                },
            },
            "hubs": {
                "placeholder": "script.plex/cinema/placeholder.png",
                "role_focus": "script.plex/cinema/role-focus.png",
                "masks": {
                    "poster": "script.plex/cinema/mask-poster.png",
                    "square": "script.plex/cinema/mask-square.png",
                    "ar16x9": "script.plex/cinema/mask-16x9.png",
                    "cover": "script.plex/cinema/mask-cover.png",
                },
                "focus_frame": {
                    "texture": "script.plex/cinema/focus-frame.png",
                    "border": 24,
                }
            },
        },
        "modern-dotted": {
            "INHERIT": "modern",
            "player": {
                "skip_icon": {
                    "focus": "script.plex/buttons/player/modern-dotted/skip-forward-focus.png",
                    "nofocus": "script.plex/buttons/player/modern-dotted/skip-forward.png",
                },
            },
            "assets": {
                "buttons": {
                    "base": "script.plex/buttons/player/modern-dotted/",
                    "focusSuffix": "-focus",
                }
            },
            "buttons": {
                "useFocusColor": False,
                "zoomPlayButton": False,
            }
        }
    }
}
