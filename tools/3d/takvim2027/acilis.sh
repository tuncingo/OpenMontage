#!/usr/bin/env bash
# Açılış: STS-135 yayınından gerçek telsiz diyaloğu (1095,55. sn, 4,1 sn) ve rampadaki mekik görüntüsü (1123,8. sn). acilis.sh <çalışma klasörü>
# Sözler NASA'nın kendi altyazısından: "NTD, CLS. We are ready to go." / "All right. Very good."  (altyazı yayından ~4 sn geride)
set -e; cd "$1"; N="NHQ_2021_0708_NASA%27s%20Final%20Space%20Shuttle%20Launch%2010th%20Anniversary%20Replay"; U="https://images-assets.nasa.gov/video/$N/$N~orig.mp4"
mkdir -p a0; ffmpeg -v error -y -ss 1123.8 -i "$U" -an -vf "crop=1264:711,scale=1920:1080:flags=lanczos,unsharp=5:5:0.5,fps=30" -frames:v 92 -q:v 2 a0/%04d.jpg
ffmpeg -v error -y -ss 1095.55 -t 4.1 -i "$U" -vn -af "loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,afade=t=in:d=0.05,afade=t=out:st=4.0:d=0.1" -ac 2 s1.wav
ffmpeg -v error -y -i r.wav -t 1.6 -af "volume=-8dB,afade=t=in:d=0.5,afade=t=out:st=1.1:d=0.5" r1.wav   # kalkış görüntüsüyle giren motor sesi, telsizin altında
