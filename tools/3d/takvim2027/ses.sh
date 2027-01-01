#!/usr/bin/env bash
# Giriş sesi: gerçek kalkış telsizi (4,2 sn), sonra konuşmasız motor sesi (kısık), sonra müzik. ses.sh <çalışma klasörü> <müzik.mp3>
set -e; cd "$1"
ffmpeg -v error -y -ss 8.2 -t 4.5 -i sh.mov -af "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,afade=t=in:d=0.05,afade=t=out:st=4.05:d=0.45" s1.wav
ffmpeg -v error -y -ss 16.35 -t 1.7 -i sh.mov -af aresample=48000 r0.wav
ffmpeg -v error -y $(for i in 1 2 3 4 5 6 7 8; do printf -- '-i r0.wav '; done) -filter_complex "[0][1]acrossfade=d=0.5[a];[a][2]acrossfade=d=0.5[b];[b][3]acrossfade=d=0.5[c];[c][4]acrossfade=d=0.5[d];[d][5]acrossfade=d=0.5[e];[e][6]acrossfade=d=0.5[f];[f][7]acrossfade=d=0.5,volume=4dB,afade=t=in:d=0.4,afade=t=out:st=5.6:d=2.6[o]" -map "[o]" r.wav
ffmpeg -v error -y -i s1.wav -i r.wav -i "$2" -filter_complex "[1]adelay=4050:all=1[r];[2]atrim=0:31,loudnorm=I=-24:TP=-3,aresample=48000,afade=t=in:d=2.5,afade=t=out:st=28:d=2.9,adelay=4000:all=1[m];[0][r][m]amix=inputs=3:normalize=0,apad,atrim=0:35,alimiter=limit=0.89[o]" -map "[o]" -ar 48000 ses.wav
