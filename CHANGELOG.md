# Changelog

## 0.3.0

- **Softer, more even colours in all ten themes.** Body text drops from about 10–12:1 to about 7.5:1, and the syntax colours share one lightness, so code reads evenly instead of some colours jumping out. Theme names and IDs stay the same.
- **Every editor sits right at Orca's limit**: L*22 for the dark themes and L*85 for the light ones, the lightest dark and darkest light that Orca will still paint. The window, sidebars and terminal stay within a few points of it.
- **Git colours and links have their own inks**, and the current line, selection and selected rows are tinted in each theme's own hue.
- **Oyster is neutral grey and Steelhead neutral graphite**, which sets them further apart from Harbor Fog and Shoal.
- The build checks selected code at 3:1 and comments on the current line at 3.5:1, besides the existing rules.

## 0.2.0

- **Four new themes, ten in all.** Sandbar is a light theme in warm sand with a deep petrol accent. Reef (deep pine-teal, coral accent), Cuttlefish (warm cocoa brown-grey, amber accent) and Abyss (deep petrol water, apricot accent) are dark. Each has a matching terminal theme, and each looks clearly different from the six that were already here.
- **Diff lines in the agent chat are checked too.** Orca mixes a diff's colour into the chat text, and drops the theme's diff tints when that mix misses 4.5:1. The build now checks it, so the new dark themes keep their diff colours.
- **Catalog pictures in pairs.** The catalog shows up to six pictures, so each one now shows two themes; the README still has one per theme.

## 0.1.2

- **Fixed: the dark themes really paint the agent chat now.** 0.1.1 fixed one colour, but Orca still rejected the dark themes' secondary text on its quiet fills, and with it their background, so the chat and a few surfaces stayed Orca's near-black. Secondary text, chat selection, inline code and diff lines are tuned to Orca's rules now, and the build checks those pairs.

## 0.1.1

- **The agent chat follows the dark themes.** In Shoal, Steelhead and Bluefin the chat stayed black: its secondary text missed Orca's 4.5:1 rule on the chat background, so Orca dropped the theme's chat colours. That text is a step lighter now, and the build checks the chat too.

## 0.1.0

The lightest dark, the darkest light. The first version of fishbone Themes: six mid-tone themes for Orca, between the usual very dark and very light.

- **Three light themes, dimmed down.** Harbor Fog (blue-grey), Tidewater (teal-grey) and Oyster (neutral grey, the dimmest window).
- **Three dark themes, lifted up.** Shoal (slate blue), Steelhead (graphite) and Bluefin (denim navy). Their window and terminal are mid-tone; their code editor is darker, because Orca only paints a theme's editor when its fallback syntax colours stay readable on it.
- **Matching terminal themes** for all six.
- **Checked for contrast.** Body text at least 7:1 (6:1 on popovers); secondary text, syntax, diff and terminal colours at least 4.5:1; comments at least 4.2:1. The build refuses to write a theme that misses one, or whose editor Orca wouldn't paint.
- Each theme covers the interface, sidebars, tabs, links, selection, diffs, git file colours and code colours.
- Part of the fishbone family: the fishbone logo and icon. Needs Orca 1.4.274 or later, like the rest of the family.
- Content only: no code runs.
