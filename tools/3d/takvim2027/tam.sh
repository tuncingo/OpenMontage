#!/usr/bin/env bash
# Tam bölüm kareleri: tam.sh <çalışma klasörü> ; kaldığı yerden devam eder, 4 süreç
W=$1; export NODE_PATH=$(npm root -g); cd "$(dirname "$0")"; N=$(python3 -c "import json;print(json.load(open('$W/bolum.json'))['toplam_kare'])"); mkdir -p $W/k
seq 0 200 $((N-1)) | xargs -P4 -I{} bash -c 'a={}; b=$((a+199)); [ $b -ge '$N' ] && b=$(('$N'-1)); L=$(for i in $(seq $a $b); do [ -s '$W'/k/$(printf %05d $i).jpg ] || echo -n "$i,"; done); [ -z "$L" ] || node render.js '$W' "$L"'
echo "TAMAM: $(ls $W/k | wc -l) / $N kare"
