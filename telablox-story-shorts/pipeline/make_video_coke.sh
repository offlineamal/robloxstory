#!/bin/sh
# Coke Town final assembly: frames + mix + light comedy grade + one-word subtitles
# usage: sh make_video_coke.sh [out.mp4] [seconds]
cd "$(dirname "$0")"
OUT=${1:-coke_town.mp4}
DUR=${2:-86.5}
FR=${FRAMES:-frames_coke}
G="eq=saturation=1.12:contrast=1.04"
G="$G,eq=contrast=1.12:brightness=-0.03:saturation=0.9:enable='between(t,68.4,69.5)'"
G="$G,eq=saturation=1.35:enable='between(t,71.4,73.6)'"
ffmpeg -v error -y -framerate 30 -i "$FR/f_%04d.jpg" -i sfx/mix.wav -t "$DUR" \
  -filter_complex "[0:v]$G,format=gbrp,split[a][b];[b]scale=270:480,gblur=sigma=6,scale=1080:1920,curves=all='0/0 0.55/0 1/0.9'[glow];[a][glow]blend=all_mode=screen:all_opacity=0.3,format=yuv420p,vignette=PI/7,subtitles=subs.ass[v]" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 15 -tune animation -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "done $OUT"
