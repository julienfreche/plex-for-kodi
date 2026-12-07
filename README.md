# PlexMod for Kodi, with the Cinema theme

This is a personal fork of [PlexMod for Kodi](https://github.com/pannal/plex-for-kodi) (PM4K) by pannal. It adds
**Cinema**, an optional theme with a cleaner, more modern look, and the theming hooks it needs. Everything else is
upstream's add-on, unchanged: the five existing themes render exactly as they do upstream.

It is not an official Plex or PM4K release, and it is not endorsed by either.

## What Cinema changes

- **Home:**
  - library pills centred at the top, with a selection marker that glides between them
  - a hero area showing the focused item's backdrop, title logo, details and time left
  - rounded artwork with a white focus outline, and a thin progress bar inside the artwork
- **Film, show, season and episode screens:**
  - text on the left and artwork on the right, with the buttons in the same place on every screen
  - Play as a labelled pill ("Resume" for an item in progress)
- **Search:** a full-page layout with section pills and a line naming the server being searched.
- **Player overlay:** a seek bar set inside the screen, soft fades instead of solid bands, and labels on the skip
  buttons saying how far they jump.
- **Everywhere else:** white focus and selection, sentence-case headings, and watched badges and unwatched counts
  that follow the artwork's rounded corner.

It is built for 4K: the theme avoids stacked full-screen layers so that Home stays close to 60 fps at 3840x2160 on a
low-power CoreELEC box.

## Theming hooks (useful to any theme)

- A theme can ship its own templates (`template_dir` in the theme's values, templates in
  `resources/skins/Main/1080i/templates/themes/<name>/`), falling back to the shared ones.
- Colours, artwork masks, focus frames, column layouts, capitalisation and other geometry are theme values instead of
  numbers in the templates.
- Python can read the active theme's values (`util.themeValue()`).
- Optional behaviours, off unless a theme turns them on: the focused Home item as window properties, a delay before
  the backdrop follows the focus, a refresh button in the top bar, and the OSD on pause.

## Fixes offered upstream

- [pannal/plex-for-kodi#349](https://github.com/pannal/plex-for-kodi/pull/349): Home's hubs could be drawn over a
  library that stays selected.

## Trying it

1. Install the add-on from this repository's `modern-ui` branch, as described under "Manual" in upstream's
   [README](https://github.com/pannal/plex-for-kodi#manual). It uses upstream's add-on id, `script.plexmod`, so it
   replaces an installed PM4K.
2. In the add-on, open **Settings > User Interface > Theme** and choose **Cinema**.

Tested on CoreELEC with Kodi 22 at 4K. Screens checked by hand: Home, libraries, film, show, season and episode
screens, artist and album, search, settings, menus and the player overlay. Playlists, photos, the music player, user
selection and sign-in were only checked from their generated layout.

## Branches

| Branch | Contents |
|---|---|
| `modern-ui` | the Cinema theme and the hooks, on top of upstream's `develop_kodi21` |
| `fix/...` | single fixes offered to upstream as pull requests |
| `develop_kodi21` | upstream's branch, as forked |

## Tests

```
pip install requests six pytest
python -m pytest -q
```

The tests need neither Kodi nor a Plex server. The theme tests render every window of every theme offline.

## License and credits

GPL-2.0, as upstream: see [LICENSE.txt](LICENSE.txt). PM4K is by pannal and its contributors, based on Plex's original
Plex for Kodi.
