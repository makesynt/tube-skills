#!/usr/bin/env bash
set -euo pipefail
: "${PY:=python}"
test ! -e Rain-Crossing-V2.mp4 || { echo "Existing output. Use a fresh folder."; exit 1; }
W=1920 SS=1.8 S=7 OUT=master "$PY" -u render.py 0:240 2>&1 | tee render.log
ffmpeg -hide_banner -nostdin -loglevel error -xerror -n -f image2 -framerate 24 -start_number 0 -i master/%04d.jpg -frames:v 240 -filter_threads 4 -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an -c:v libx264 -threads 7 -crf 14 -preset slow -g 48 -metadata title="雨夜都市 · 黄伞 第二版" -movflags +faststart Rain-Crossing-V2.mp4
sha256sum Rain-Crossing-V2.mp4 > Rain-Crossing-V2.sha256
"$PY" check.py
