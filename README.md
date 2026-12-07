# PlexMod for Kodi, with the Cinema theme

This is a personal fork of [PlexMod for Kodi](https://github.com/pannal/plex-for-kodi) (PM4K) by pannal. It adds
**Cinema**, an optional theme with a cleaner, more modern look, and the theming hooks it needs. Everything else is
upstream's add-on, unchanged: the five existing themes render exactly as they do upstream.

It is not an official Plex or PM4K release, and it is not endorsed by either.

![Home with the hero area and Continue Watching](docs/screenshots/home.jpg)

## The aim: 4K at 60 fps on a modest box

Cinema is designed for a native 3840x2160 interface at 60 fps on a low-power CoreELEC box: the one it is developed on
is a Fire TV Cube (3rd generation) running CoreELEC with Kodi 22, an Amlogic chip with a Mali-G52 GPU and 2 GB of
memory. At 4K that GPU is limited by how many pixels it can fill per frame, so the theme avoids stacked full-screen
layers: the backdrop's darkening is baked into one texture, artwork sits on opaque cards, and rounded corners come from
masks rather than extra layers.

Measured on that box at 4K (average frames per second on Home):

| Motion | Cinema |
|---|---|
| Moving along a row | 58 |
| Moving between rows | 53-54 |
| Switching libraries (rows reload) | 40 |

Moving along rows is the target, and it is close to 60. Switching libraries is limited by the rows being rebuilt, not
by the drawing.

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

## Screenshots

All taken on the box at 4K, scaled down to 1920 pixels wide.

| | |
|---|---|
| ![A library's rows](docs/screenshots/library-rows.jpg) | ![Library grid](docs/screenshots/library-grid.jpg) |
| A library's rows, with Continue Watching | Library grid |
| ![Film screen](docs/screenshots/film.jpg) | ![Search](docs/screenshots/search.jpg) |
| Film screen, with Resume for a film in progress | Search |
| ![TV library grid](docs/screenshots/shows-grid.jpg) | ![Show screen](docs/screenshots/show.jpg) |
| TV library grid | Show screen |
| ![Season's episodes](docs/screenshots/episodes.jpg) | ![Player overlay](docs/screenshots/player.jpg) |
| A season's episodes | Player overlay, paused (Kodi's screenshots leave out the video layer) |

The library in these screenshots holds only free media from the Internet Archive:
- **Blender open movies, under [CC BY](https://creativecommons.org/licenses/by/3.0/), (c) Blender Foundation,
  blender.org:** Big Buck Bunny, Elephants Dream, Sintel, Tears of Steel, Cosmos Laundromat and Caminandes.
- **Public-domain films and series:** Night of the Living Dead, His Girl Friday, The General, Sherlock Jr., The Beverly
  Hillbillies, Bonanza and Sherlock Holmes (1954).

Posters, backdrops and descriptions come from Plex's metadata.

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
