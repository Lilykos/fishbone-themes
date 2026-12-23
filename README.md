<div align="center">

<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="branding/fishbone/wordmark-full-dark.svg">
    <img src="branding/fishbone/wordmark-full.svg" width="315" alt="fishbone Themes">
  </picture>
</h1>

**The lightest dark, the darkest light.**<br>
Ten mid-tone themes for [Orca](https://orca.dev): light themes dimmed down, dark themes lifted up.

[![Release](https://img.shields.io/github/v/release/Lilykos/fishbone-themes?color=3a5a86)](https://github.com/Lilykos/fishbone-themes/releases)
[![Orca](https://img.shields.io/badge/Orca-1.4.274%2B-3a5a86)](https://orca.dev)
[![License: MIT](https://img.shields.io/badge/license-MIT-3a5a86)](LICENSE)

</div>

<img src="images/cover.png" alt="fishbone Themes: mockups of Orca in Harbor Fog and Shoal, with the tagline 'The lightest dark, the darkest light'">

## Why the middle

Most themes sit at the ends of the scale: near-black dark themes and near-white light ones. Those ends are where
glare lives. Bright text on black halos, and a white page shines back at you. fishbone Themes stays away from
both: the light themes are a few steps darker than paper, and the dark themes a few steps lighter than ink. Every
colour is tuned for that middle ground, so text stays crisp without the contrast being harsh: body text sits
at about 7.5:1 rather than near-white or near-black, and the syntax colours share one lightness, so code reads evenly.

Each theme colours the whole app, the code editor and the terminal. Most keep to cool, quiet blue-greys; Sandbar,
Reef, Cuttlefish and Abyss bring in warm sand, pine water, cocoa and deep petrol.

## The themes

| | Theme | Look |
|---|---|---|
| Light | **Harbor Fog** | Cool blue-grey, navy accent. |
| Light | **Tidewater** | Teal-grey, deep teal accent. |
| Light | **Oyster** | Neutral grey, indigo accent. |
| Light | **Sandbar** | Warm sand and linen, deep petrol accent. |
| Dark | **Shoal** | Slate blue, ice-blue accent. |
| Dark | **Steelhead** | Neutral graphite, periwinkle accent. |
| Dark | **Bluefin** | Denim navy, warm sand accent. |
| Dark | **Reef** | Deep pine-teal, coral accent. |
| Dark | **Cuttlefish** | Warm cocoa brown-grey, amber accent. |
| Dark | **Abyss** | Deep petrol water, warm apricot accent. |

<img src="images/screenshot-harbor-fog.png" width="49%" alt="fishbone Harbor Fog, a light blue-grey theme"> <img src="images/screenshot-shoal.png" width="49%" alt="fishbone Shoal, a slate-blue dark theme">
<img src="images/screenshot-tidewater.png" width="49%" alt="fishbone Tidewater, a light teal-grey theme"> <img src="images/screenshot-steelhead.png" width="49%" alt="fishbone Steelhead, a graphite dark theme">
<img src="images/screenshot-oyster.png" width="49%" alt="fishbone Oyster, a light neutral grey theme"> <img src="images/screenshot-bluefin.png" width="49%" alt="fishbone Bluefin, a denim-navy dark theme">
<img src="images/screenshot-sandbar.png" width="49%" alt="fishbone Sandbar, a light warm-sand theme"> <img src="images/screenshot-cuttlefish.png" width="49%" alt="fishbone Cuttlefish, a cocoa brown-grey dark theme">
<img src="images/screenshot-reef.png" width="49%" alt="fishbone Reef, a pine-teal dark theme"> <img src="images/screenshot-abyss.png" width="49%" alt="fishbone Abyss, a deep petrol-blue dark theme">

The pictures are mockups drawn in each theme's colours, not screenshots of Orca.

## Install

Needs Orca 1.4.274 or later.

```sh
orca plugin install Lilykos/fishbone-themes
```

Then pick them in Orca Settings › Appearance: a Light and a Dark theme under Interface, and the matching terminal
themes under Terminal themes. They're all named "fishbone …". Orca uses your Light theme or your Dark theme
depending on its mode, so you can pair any light one with any dark one.

## How readable is it?

Every colour is checked against the surfaces it sits on (WCAG contrast). Body text reaches at least 7:1 in the
editor and 6:1 on the window, sidebars, cards and terminal. Secondary text, syntax, links, Git colours, diff text in
the chat and the twelve ANSI hues reach 4.5:1. Comments reach 4.5:1 on the editor and 3.5:1 on the current line,
and selected code keeps at least 3:1.

| Themes | Window L* | Editor L* | Terminal L* |
|---|---|---|---|
| Light (all four) | 81 | 85 | 85 |
| Dark (all six) | 26 | 22 | 22 |

L* is lightness, from 0 (black) to 100 (white). For comparison: Nord is about 22, One Dark about 18, Solarized Light
about 97, GitHub Light 100.

Each editor sits right at the limit Orca allows. Orca only paints a theme's code editor while Monaco's built-in
syntax colours keep 3:1 on its background, which holds dark editors at about L*22 or below and light ones at
about L*84 or above. The window stays within a few points of the editor instead of drifting towards grey, and the
in-between feel comes from the softer text and syntax colours.

## Changing a colour

Colours live in `palettes.json`. `themes/` and `terminal/` are generated, so don't edit them by hand.

```sh
python3 scripts/build.py           # checks contrast, then writes themes/ and terminal/
python3 scripts/build.py --check   # checks only
sh scripts/media/render.sh         # redraws the images in images/ (needs Google Chrome)
```

The build refuses to write if any colour misses its contrast target, and says which one.

## Licence

MIT
