#!/bin/bash
# usage: finish_music.sh lyria.mp3
set -e
cd /home/claude/build
ffmpeg -v error -y -i vo_track.wav -i "$1" -i sfx.wav -filter_complex "\
[1:a]aresample=44100,apad,atrim=0:147.02,afade=t=out:st=144.5:d=2.5,volume=0.8[mus];\
[0:a]aformat=channel_layouts=stereo,asplit=2[v1][v2];\
[mus][v1]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450:makeup=1[md];\
[2:a]volume=0.6[fx];\
[md][fx][v2]amix=inputs=3:normalize=0:weights=1 1 1.15,loudnorm=I=-14:TP=-1.5[out]" -map "[out]" -ar 44100 mix2.wav
ffmpeg -v error -y -i video.mp4 -i mix2.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest DoiNgum_SALAstyle_VO_Lyria.mp4
echo done
