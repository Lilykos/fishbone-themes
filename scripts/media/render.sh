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
poster oyster "Light theme" "Oyster" "Nearly neutral cool grey with an indigo accent. The dimmest of the three light themes."
poster shoal "Dark theme" "Shoal" "Slate blue with an ice-blue accent. A dark theme, lifted up off black."
poster steelhead "Dark theme" "Steelhead" "Graphite with a faint blue cast and a periwinkle accent."
poster bluefin "Dark theme" "Bluefin" "Denim navy with a warm sand accent."
for f in cover social-preview screenshot-harbor-fog screenshot-tidewater screenshot-oyster screenshot-shoal screenshot-steelhead screenshot-bluefin; do
  [ -s "images/$f.png" ] || { echo "images/$f.png was not written" >&2; exit 1; }
done
echo "images/ updated"
