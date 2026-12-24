#!/bin/bash
# bash film.sh ARA_KARE_KLASORU CIKTI.mp4   — çekimleri çapraz geçişle birleştirir (24 fps, 1080p)
set -e; K=$1; O=$2; S=(a_drone b_cadde c_havuz d_ticari e_gece); G=0.7; I=(); F=""; T=0
for i in "${!S[@]}"; do I+=(-framerate 24 -i "$K/${S[$i]}/%04d.jpg"); F+="[$i:v]scale=1920:1080:flags=lanczos,unsharp=5:5:0.35,format=yuv420p,settb=1/24,setpts=N[v$i];"; done
P="v0"; T=$(ls "$K/${S[0]}" | wc -l); T=$(echo "$T/24" | bc -l)
for i in 1 2 3 4; do B=$(echo "$T-$G" | bc -l); F+="[$P][v$i]xfade=transition=fade:duration=$G:offset=$B[x$i];"; P="x$i"; N=$(ls "$K/${S[$i]}" | wc -l); T=$(echo "$T-$G+$N/24" | bc -l); done
E=$(echo "$T-1.2" | bc -l); F+="[$P]fade=t=in:d=0.6,fade=t=out:st=$E:d=1.2[o]"
ffmpeg -v error -y "${I[@]}" -filter_complex "$F" -map "[o]" -r 24 -c:v libx264 -crf 19 -preset medium -movflags +faststart "$O"
