#!/usr/bin/env bash
# 3B deneme klibi (8 sn, 1920x1080, 30 fps): tools/3d/klip.sh <çalışma klasörü> [cikti.mp4]
# Klasörde model/bennu.stl (https://science.nasa.gov/3d-resources/asteroid-101955-bennu/) olmalı. Ücretli hizmet yok; three.js npm'den kurulur.
set -euo pipefail
D=$(dirname "$(readlink -f "$0")"); W=$(readlink -f "$1"); OUT=${2:-$W/bennu_3d.mp4}
export NODE_PATH=${NODE_PATH:-$(npm root -g)}
mkdir -p "$W/three" "$W/kareler"
[ -d "$W/three/node_modules/three" ] || (cd "$W/three" && npm init -y >/dev/null && npm i three@0.170 --silent)
python3 "$D/geometri.py" "$W/model/bennu.stl" "$W/three"
node "$D/render_three.js" "$W/three" "$W/kareler" hepsi
F=/usr/share/fonts/opentype/inter
ffmpeg -loglevel error -y -framerate 30 -i "$W/kareler/k_%04d.jpg" -vf "\
drawtext=fontfile=$F/Inter-SemiBold.otf:text='3D VISUALIZATION (based on NASA data)':fontsize=38:fontcolor=white:box=1:boxcolor=0x05070C@0.75:boxborderw=14:x=70:y=60,\
drawtext=fontfile=$F/Inter-Regular.otf:text='Shape\: NASA Bennu model (OSIRIS-REx). Rocks and surface texture\: illustrative.':fontsize=28:fontcolor=white:box=1:boxcolor=0x05070C@0.75:boxborderw=10:x=70:y=h-80" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$OUT"
