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

Most themes are very dark or very light. These sit in the middle, so neither end glares.

| Theme | Base | Look | Editor | Lightness (L*) | Text contrast |
|---|---|---|---|---|---|
| **Harbor Fog** | light | Cool blue-grey, navy accent. | `#d0d6de` | 85 | 10.8:1 |
| **Tidewater** | light | Teal-grey, deep teal accent. | `#cdd8d8` | 86 | 10.7:1 |
| **Oyster** | light | Nearly neutral cool grey, indigo accent. The dimmest of the three. | `#c4c7cc` | 80 | 10.9:1 |
| **Shoal** | dark | Slate blue, ice-blue accent. | `#424b5d` | 32 | 7.3:1 |
| **Steelhead** | dark | Graphite with a faint blue cast, periwinkle accent. | `#45484f` | 31 | 7.5:1 |
| **Bluefin** | dark | Denim navy, warm sand accent. | `#3f4a66` | 32 | 7.3:1 |

For comparison: Nord's background is about L* 22, One Dark about 18, Solarized Light about 97, GitHub Light 100.

Every colour is checked against the surfaces it sits on (WCAG contrast): body text at least 7:1 (6:1 on
popovers), secondary text, syntax and diff colours at least 4.5:1, comments at least 4.2:1.

## Install

Needs Orca 1.4.274 or later.

```sh
orca plugin install Lilykos/fishbone-themes
```

Then pick a theme in Orca Settings › Appearance. They're listed under "fishbone".

To try a local copy instead: `orca plugin dev load .` from this folder.

## Changing a colour

Colours live in `palettes.json`. `themes/` is generated, so don't edit it by hand.

```sh
python3 scripts/build.py           # checks contrast, then writes themes/*.json
python3 scripts/build.py --check   # checks only
```

The build refuses to write if any colour misses its contrast target, and says which one.

## Licence

MIT
