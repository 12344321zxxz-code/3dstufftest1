#!/bin/sh
# copies only what the browser needs into $1
set -e; cd "$(dirname "$0")/.."; rm -rf "$1"; mkdir -p "$1/assets"; cp -r index.html js vendor "$1/"; cp -r assets/tex assets/audio assets/zones "$1/assets/"; cp assets/materials.json assets/audio.json assets/world.json assets/props.json assets/props.mesh.json assets/probes.json assets/probes.mesh.json "$1/assets/"; python3 tools/pack.py "$1"
