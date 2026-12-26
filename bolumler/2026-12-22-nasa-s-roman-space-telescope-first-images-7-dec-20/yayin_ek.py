#!/usr/bin/env python3
"""`kurul.py yayin` sonrasında çalıştır: render'dan ölçülen bölüm zamanlarını geri koyar, yeni takvimi ve deneme notunu ekler."""
import os
import re
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(D))
p = D + "/yayin_paketi.md"
s = open(p, encoding="utf-8").read()
# 1) bölüm zamanları: final videodan ölçülmüş hali (commit d032b7c)
eski = subprocess.run(["git", "-C", ROOT, "show", "d032b7c:" + os.path.relpath(p, ROOT)], capture_output=True, text=True, check=True).stdout
satir = re.compile(r"^\d\d:\d\d .*$", re.M)
dogru, simdi = satir.findall(eski), satir.findall(s)
assert len(dogru) == len(simdi), (len(dogru), len(simdi))
for a, b in zip(simdi, dogru):
    s = s.replace("\n" + a + "\n", "\n" + b + "\n", 1)
# 2) takvim
i, j = s.index("### Yayın takvimi"), s.index("### Başlık")
s = s[:i] + """### Yayın takvimi
- **Ana video:** Pazar 27 Aralık 2026, 22:00 TR
- Short 1: Pazartesi 28 Aralık, 20:00 TR (**deneme sürümü**)
- Short 2: Çarşamba 30 Aralık, 20:00 TR
- Short 3: Cumartesi 2 Ocak 2027, 20:00 TR
- Short 4: Pazartesi 4 Ocak 2027, 20:00 TR

""" + s[j:]
# 3) Shorts notları
s = s.replace("## 2. Shorts\n", """## 2. Shorts

**Studio karşılaştırması:** Short 1 **deneme sürümü**dür. Yeni öğeler: (1) üstte süreli ilerleme çubuğu ve adım etiketi, (2) ilk 1,5 sn büyük rakamla açılış ("300M+"), (3) kelime vurgulu altyazı. Short 2-4 standart şablondur. Tek sürüm vardır; karşılaştırma Short 2-4'e karşı yapılır (konular ve günler farklı olduğu için kesin bir A/B testi değildir).

**Yüklemeden önce:** açıklama ve sabit yorumlardaki `VIDEO_ID` yerine ana videonun kimliğini yaz.
""", 1)
s = re.sub(r" · bölümde yaklaşık [0-9:–]+", "", s)
for n in (1, 2, 3, 4):
    s = s.replace(f"shorts/short_{n}.mp4`", f"shorts/short_{n}.mp4` · hazır kapak: `shorts/kapak_{n}.jpg` (anahtar kelime turuncu italik)")
open(p, "w", encoding="utf-8").write(s)
