<div align="center">

<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="branding/fishbone/wordmark-full-dark.svg">
    <img src="branding/fishbone/wordmark-full.svg" width="315" alt="fishbone Themes">
  </picture>
</h1>

**Six mid-tone themes for [Orca](https://orca.dev): light themes dimmed down, dark themes lifted up.**

[![Orca](https://img.shields.io/badge/Orca-1.4.274%2B-3a5a86)](https://orca.dev)
[![License: MIT](https://img.shields.io/badge/license-MIT-3a5a86)](LICENSE)

</div>

Most themes are very dark or very light. These sit in the middle, so neither end glares. Each theme
colours the whole app, the code editor and the terminal.

<img src="images/harbor-fog.png" width="49%" alt="Mockup of Orca in fishbone Harbor Fog, a light blue-grey theme"> <img src="images/shoal.png" width="49%" alt="Mockup of Orca in fishbone Shoal, a slate-blue dark theme">

All six are in [`images/`](images/) (mockups, drawn in each theme's colours).

| Theme | Base | Look | Window L* | Editor L* | Terminal L* |
|---|---|---|---|---|---|
| **Harbor Fog** | light | Cool blue-grey, navy accent. | 82 | 85 | 85 |
| **Tidewater** | light | Teal-grey, deep teal accent. | 82 | 86 | 86 |
| **Oyster** | light | Nearly neutral cool grey, indigo accent. The dimmest window of the three. | 77 | 85 | 80 |
| **Shoal** | dark | Slate blue, ice-blue accent. | 29 | 22 | 32 |
| **Steelhead** | dark | Graphite with a faint blue cast, periwinkle accent. | 28 | 22 | 31 |
| **Bluefin** | dark | Denim navy, warm sand accent. | 29 | 22 | 32 |

L* is lightness, from 0 (black) to 100 (white). For comparison: Nord is about 22, One Dark about 18,
Solarized Light about 97, GitHub Light 100.

The dark themes' code editors are darker than their window and terminal. Orca only paints a theme's
editor when its own fallback syntax colours stay readable on it, which rules out a mid-tone dark editor;
the build checks this, so every theme's editor shows in Orca as designed.

Every colour is checked against the surfaces it sits on (WCAG contrast): body text at least 7:1 (6:1 on
popovers), secondary text, syntax, diff and terminal colours at least 4.5:1, comments at least 4.2:1.

## Install

Needs Orca 1.4.274 or later.

```sh
orca plugin install Lilykos/fishbone-themes
```

Then pick them in Orca Settings › Appearance: a Light and a Dark theme under Interface, and the matching
terminal themes under Terminal themes. They're all named "fishbone …".

To try a local copy instead: `orca plugin dev load .` from this folder.

## Changing a colour

Colours live in `palettes.json`. `themes/` and `terminal/` are generated, so don't edit them by hand.

```sh
python3 scripts/build.py           # checks contrast, then writes themes/ and terminal/
python3 scripts/build.py --check   # checks only
```

The build refuses to write if any colour misses its contrast target, and says which one.

## Licence

MIT
