#!/bin/sh
# Regenerates the listing images in images/ with headless Chrome. Run from the repo root: sh scripts/media/render.sh
# The theme windows are mockups drawn from palettes.json by mockup.py (into scripts/media/windows/, not committed).
# The plugin icon is branding/fishbone/icon.png, made with the fishbone brand files, not here.
set -e
CH="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
shot() { "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --virtual-time-budget=4000 "$@" >/dev/null 2>&1; }
M="$PWD/scripts/media"
mkdir -p images
python3 "$M/mockup.py" "$M/windows" >/dev/null
shot --window-size=1600,1000 --screenshot=images/cover.png "file://$M/cover.html"
shot --window-size=1280,640 --screenshot=images/social-preview.png "file://$M/social.html"
# poster SLUG KICKER TITLE CAPTION: one 1600x1000 screenshot of that theme's window.
poster() {
  q=$(python3 -c 'import sys, urllib.parse as u; print(u.urlencode(dict(zip("sktc", sys.argv[1:]))))' "$@")
  shot --window-size=1600,1000 --screenshot="images/screenshot-$1.png" "file://$M/shot.html?$q"
}
poster harbor-fog "Light theme" "Harbor Fog" "Cool blue-grey with a navy accent. A light theme, dimmed down so it doesn't glare."
poster tidewater "Light theme" "Tidewater" "Teal-grey with a deep teal accent: a touch greener than Harbor Fog."
poster oyster "Light theme" "Oyster" "Nearly neutral cool grey with an indigo accent. The dimmest of the light themes."
poster sandbar "Light theme" "Sandbar" "Warm sand with a deep petrol accent: Solarized Light's warmth, dimmed down."
poster shoal "Dark theme" "Shoal" "Slate blue with an ice-blue accent. A dark theme, lifted up off black."
poster steelhead "Dark theme" "Steelhead" "Graphite with a faint blue cast and a periwinkle accent."
poster bluefin "Dark theme" "Bluefin" "Denim navy with a warm sand accent."
poster reef "Dark theme" "Reef" "Deep pine-teal with a coral accent."
poster cuttlefish "Dark theme" "Cuttlefish" "Warm cocoa brown-grey with an amber accent."
poster abyss "Dark theme" "Abyss" "Deep petrol water with a warm apricot accent."
# pair NAME A B KICKER TITLE CAPTION: two windows in one image, for the catalog (it takes at most 6 screenshots).
pair() {
  n=$1; shift
  q=$(python3 -c 'import sys, urllib.parse as u; print(u.urlencode(dict(zip("abktc", sys.argv[1:]))))' "$@")
  shot --window-size=1600,1000 --screenshot="images/pair-$n.png" "file://$M/pair.html?$q"
}
pair harbor-fog-shoal harbor-fog shoal "Light and dark" "Harbor Fog and Shoal" "Cool blue-grey, and slate blue lifted off black."
pair tidewater-steelhead tidewater steelhead "Light and dark" "Tidewater and Steelhead" "Teal-grey, and graphite with a periwinkle accent."
pair oyster-bluefin oyster bluefin "Light and dark" "Oyster and Bluefin" "Neutral cool grey, and denim navy with a sand accent."
pair sandbar-cuttlefish sandbar cuttlefish "Light and dark" "Sandbar and Cuttlefish" "Warm sand, and cocoa brown-grey with an amber accent."
pair reef-abyss reef abyss "Two dark themes" "Reef and Abyss" "Deep pine-teal with coral, and deep petrol with apricot."
for f in cover social-preview \
    screenshot-harbor-fog screenshot-tidewater screenshot-oyster screenshot-sandbar \
    screenshot-shoal screenshot-steelhead screenshot-bluefin screenshot-reef screenshot-cuttlefish screenshot-abyss \
    pair-harbor-fog-shoal pair-tidewater-steelhead pair-oyster-bluefin pair-sandbar-cuttlefish pair-reef-abyss; do
  [ -s "images/$f.png" ] || { echo "images/$f.png was not written" >&2; exit 1; }
done
echo "images/ updated"
