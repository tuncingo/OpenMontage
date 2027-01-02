#!/usr/bin/env bash
# kodla.sh <çalışma klasörü> <çıktı.mp4> [video kbps=1420]: iki geçişli H.264 (GitHub 100 MB sınırı için)
set -e; W=$1; O=$2; B=${3:-1420}k; cd "$W"
V=(-framerate 30 -i k/%05d.jpg); X=(-c:v libx264 -b:v $B -maxrate 12M -bufsize 16M -pix_fmt yuv420p -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile gecis)
ffmpeg -v error -y "${V[@]}" "${X[@]}" -preset medium -pass 1 -an -f null -
ffmpeg -v error -y "${V[@]}" -i tam.wav "${X[@]}" -preset medium -pass 2 -c:a aac -b:a 160k -movflags +faststart "$O"
