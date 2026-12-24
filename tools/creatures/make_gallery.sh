#!/bin/sh
# usage: sh tools/creatures/make_gallery.sh <outdir>   the gallery as a small site of its own
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); O=$1; rm -rf "$O"; mkdir -p "$O/js" "$O/vendor/three" "$O/assets/creatures" "$O/assets/tex" "$O/assets/audio"
cp "$R/creatures.html" "$O/index.html"; cp "$R"/js/creatures.js "$R"/js/gore.js "$R"/js/gallery.js "$O/js/"; cp "$R"/vendor/three/*.js "$O/vendor/three/"; cp "$R"/vendor/three/LICENSE* "$O/vendor/three/LICENSE.txt"
cp -r "$R"/assets/creatures/. "$O/assets/creatures/"; cp "$R"/assets/tex/cobble.webp "$O/assets/tex/"; cp "$R"/assets/audio/step_stone_*.mp3 "$O/assets/audio/"; find "$O" -type f | wc -l; du -sh "$O"
