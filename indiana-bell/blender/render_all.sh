#!/bin/bash
# Render every shot (two Blender processes at a time), then assemble the film with ffmpeg.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="${1:?usage: render_all.sh OUTDIR}"
export GD_KIT_DIR="${GD_KIT_DIR:?set GD_KIT_DIR to the golden-dawn-v2 scripts/blender folder}"
SHOTS="s01 s02 s03 s04 s05 s06 s07 s08 s09 s10 s11 s12 s13 s14 s15 s16 s17 s18 s19 s20 s21"
render() {
  s=$1
  if [ -f "$OUT/$s/done" ]; then return; fi
  blender -b --factory-startup -t 2 -P "$HERE/run.py" -- "$s" final "$OUT/$s" > "$OUT/$s.log" 2>&1 && touch "$OUT/$s/done"
  echo "rendered $s"
}
mkdir -p "$OUT"
export -f render; export OUT HERE
echo $SHOTS | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'render {}'
