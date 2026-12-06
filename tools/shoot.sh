#!/usr/bin/env bash
# Screenshot a page at 375x667, 390x844 and 1440x900 with headless Chrome, Chromium or Edge.
# Usage: bash shoot.sh <file.html or URL> <output prefix>
# Writes <prefix>-375.png, <prefix>-390.png, <prefix>-1440.png. First screen only.
set -u
if [ $# -ne 2 ]; then echo "Usage: bash shoot.sh <file.html or URL> <output prefix>"; exit 2; fi
target="$1"; prefix="$2"
case "$target" in
  http://*|https://*|file://*) url="$target" ;;
  *) [ -e "$target" ] || { echo "No such file: $target"; exit 2; }
     url="file://$(cd "$(dirname "$target")" && pwd)/$(basename "$target")" ;;
esac

browser=""
for b in \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium" \
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge" \
  google-chrome google-chrome-stable chromium chromium-browser microsoft-edge msedge; do
  if [ -x "$b" ] || command -v "$b" >/dev/null 2>&1; then browser="$b"; break; fi
done
if [ -z "$browser" ]; then
  echo "No Chrome, Chromium or Edge found. Use a browser tool in the session, or ask the owner for screenshots."
  exit 3
fi

mkdir -p "$(dirname "$prefix")"
# Headless Chrome will not lay a page out narrower than about 500 px, whatever the window size.
# So the page is loaded inside a frame of the exact width and height, and the frame is shot.
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
src="$(printf '%s' "$url" | sed 's/&/\&amp;/g; s/"/\&quot;/g')"
status=0
for size in 375,667 390,844 1440,900; do
  w="${size%,*}"; h="${size#*,}"
  out="$prefix-$w.png"
  frame="$tmp/frame-$w.html"
  printf '<!doctype html><html><body style="margin:0;overflow:hidden"><iframe src="%s" style="border:0;width:%spx;height:%spx;display:block"></iframe></body></html>' "$src" "$w" "$h" > "$frame"
  if "$browser" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 \
       --virtual-time-budget=5000 --window-size="$size" --screenshot="$out" "file://$frame" >/dev/null 2>&1 && [ -s "$out" ]; then
    echo "wrote $out"
  else
    echo "FAILED $out"; status=1
  fi
done
exit $status
