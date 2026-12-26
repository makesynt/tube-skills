#!/usr/bin/env bash
set -euo pipefail
: "${PY:=python}"
: "${OUTNAME:=Three-Scenes}"
for f in Dusk-Station.mp4 Autumn-Bridge.mp4; do
  if [[ -e "$f" ]];then echo "Choose a fresh directory, found $f"; exit 1;fi
done
W=1920 SS=1.8 S=7 OUT=master "$PY" -u render.py 0:480 2>&1 | tee render.log
if grep -iqE 'shader error|^ERROR|^error ' render.log; then exit 2;fi
function encode() {
  ffmpeg -v error -nostdin -n -xerror -threads 4 -framerate 24 -start_number "$2" -i "$1/%04d.jpg" -frames:v "$3" -filter_threads 5 -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -threads 9 -crf 14 -preset medium -g 48 -metadata title="$5" -movflags +faststart "$4.mp4"
  sha256sum "$4.mp4" > "$4.sha256"
  "$PY" check.py "$4" "$3"
}
if [[ -n "${RAIN_SOURCE:-}" ]];then
  mkdir rain
  if [[ -d "$RAIN_SOURCE" ]]; then
    for i in {0..239};do
      printf -v img '%04d.jpg' "$i"
      ln -s "$(realpath "$RAIN_SOURCE/$img")" "rain/$img"
    done
  else
    ffmpeg -v error -xerror -nostdin -threads 4 -i "$RAIN_SOURCE" -filter_threads 4 -vf "scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=full,format=yuvj444p" -start_number 0 -frames:v 240 -q:v 1 -threads 4 rain/%04d.jpg
  fi
  W=1920 SS=1 S=1 OUT=links "$PY" -u render.py 480:504 2>&1 | tee cut.log
  if grep -iqE 'shader error|^ERROR|^error ' cut.log;then exit 3;fi
  "$PY" - <<'END'
from pathlib import Path
out=Path("timeline")
out.mkdir()
j=0
for folder,lo,hi in [("rain",0,228),("links",480,492),("master",12,228),("links",492,504),("master",252,480)]:
 for k in range(lo,hi):
  frame=Path(folder)/f"{k:04d}.jpg"
  assert frame.is_file() and frame.stat().st_size>60000,frame
  (out/f"{j:04d}.jpg").symlink_to(Path("..")/frame)
  j+=1
assert j==696
END
fi
encode master 0 240 Dusk-Station '暮色车站'
encode master 240 240 Autumn-Bridge '秋日古桥'
if [[ -d timeline ]]; then
 encode timeline 0 696 "$OUTNAME" '黄伞、暮色与枫叶'
fi
echo COMPLETE
