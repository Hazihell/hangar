#!/bin/bash
# crop.sh <src> <out.jpg> <x> <y> <w> <h> [cssWidth=1440]  (coords in CSS px)
src=$1; out=$2; cw=${7:-1440}
W=$(ffprobe -v error -select_streams v -show_entries stream=width -of csv=p=0 "$src")
s=$(python3 -c "print($W/$cw)")
read X Y CW CH < <(python3 -c "s=$s; print(*[round(v*s) for v in ($3,$4,$5,$6)])")
ffmpeg -loglevel error -y -i "$src" -vf "crop=$CW:$CH:$X:$Y,scale='min(1400,iw)':-2" -q:v 3 "$out" && echo "$out ${CW}x${CH} (scale $s)"
