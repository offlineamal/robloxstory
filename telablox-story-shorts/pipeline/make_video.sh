#!/bin/sh
# Final assembly: frames + mix + per-section grade + one-word subtitles -> the_last_laugh.mp4
# usage: sh make_video.sh [out.mp4] [max_seconds]
cd "$(dirname "$0")"
OUT=${1:-the_last_laugh.mp4}
DUR=${2:-76.5}
FR=${FRAMES:-frames_hq}
G="eq=saturation=1.08:contrast=1.04:enable='lt(t,54.9)'"
G="$G,eq=saturation=0.72:contrast=1.02:enable='between(t,54.9,59.04)'"
G="$G,eq=saturation=0.9:contrast=1.15:brightness=-0.03:enable='between(t,59.04,67.92)'"
G="$G,eq=saturation=0.8:enable='gte(t,67.92)',colorbalance=bs=0.06:bm=0.03:enable='gte(t,67.92)'"
ffmpeg -v error -y -framerate 30 -i "$FR/f_%04d.jpg" -i sfx/mix.wav -t "$DUR" \
  -filter_complex "[0:v]$G,format=gbrp,split[a][b];[b]scale=270:480,gblur=sigma=6,scale=1080:1920,curves=all='0/0 0.55/0 1/0.9'[glow];[a][glow]blend=all_mode=screen:all_opacity=0.35,format=yuv420p,vignette=PI/6,subtitles=subs.ass[v]"   -map "[v]" -map 1:a   -c:v libx264 -preset slow -crf 15 -tune animation -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$OUT"
echo "done $OUT"
