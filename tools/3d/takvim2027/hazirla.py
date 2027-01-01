"""2027 takvimi girişi: 3B veri + gerçek klip kareleri. Kullanım: python3 hazirla.py <çalışma klasörü>
Klasörde bm.jpg (NASA Blue Marble 21600x10800), sh.mov (STS-135, 1140. sn'den), uas.mp4 (Artemis II, 12. sn'den) olmalı.
Ay/Güneş konumu: NASA JPL DE421 (skyfield + skyfield-data, ücretsiz)."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
from skyfield.api import load, load_file
from skyfield_data import get_skyfield_data_path
from skyfield.framelib import itrs
Image.MAX_IMAGE_PIXELS = None
W = sys.argv[1]
R, B2 = 6378.137, (1 - 1 / 298.257223563) ** 2
eph = load_file(os.path.join(get_skyfield_data_path(), "de421.bsp")); ts = load.timescale(builtin=True)
d0 = 8.0  # UTC saat; 08:00 - 11:59, her dakika
t = ts.utc(2027, 8, 2, 8, np.arange(0, 240))
e = eph["earth"].at(t)
def konum(ad):  # ITRS, Dünya yarıçapı; eksen: three.js (x, z_kuzey, -y)
    p = e.observe(eph[ad]).apparent().frame_xyz(itrs).km / R
    return np.stack([p[0], p[2], -p[1]], 1)
S, M = konum("sun"), konum("moon")
iz = []
for k, (s, m) in enumerate(zip(S, M)):  # gölge ekseni x elipsoit
    q = np.array([1, 1 / np.sqrt(B2), 1]); a, b = m * q, (m - s) / np.linalg.norm(m - s) * q
    A, H, C = b @ b, a @ b, a @ a - 1
    D = H * H - A * C
    if D > 0:
        p = (a + b * (-H - D ** .5) / A) / q
        iz.append([k, float(np.degrees(np.arctan2(p[1] / B2, np.hypot(p[0], p[2])))), float(np.degrees(np.arctan2(-p[2], p[0])))])
json.dump({"t0_utc": d0, "sun": S.tolist(), "moon": M.tolist(), "iz": iz, "rmoon": 1737.4 / R, "rsun": 696000 / R}, open(f"{W}/veri.json", "w"))
for k in iz[::15]: print("UTC %02d:%02d enlem %.1f boylam %.1f" % (8 + k[0] // 60, k[0] % 60, k[1], k[2]))
im = Image.open(f"{W}/bm.jpg").convert("RGB")
im.crop((int((-25 + 180) * 60), int((90 - 60) * 60), int((75 + 180) * 60), int((90 + 15) * 60))).resize((6000, 4500)).save(f"{W}/detay.jpg", quality=94)  # boylam -25..75, enlem 60..-15
im.resize((8192, 4096), Image.LANCZOS).save(f"{W}/earth.jpg", quality=94)
def kare(src, ss, n, vf, ad):
    os.makedirs(f"{W}/{ad}", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", f"{W}/{src}", "-vf", vf + ",scale=1920:1080:flags=lanczos,unsharp=5:5:0.5,fps=30", "-frames:v", str(n), "-q:v", "2", f"{W}/{ad}/%04d.jpg"], check=True)
kare("sh.mov", 8.2, 180, "crop=1264:711", "a")
kare("sh.mov", 15.75, 144, "crop=1264:711", "b")
kare("uas.mp4", 6.5, 114, "crop=1536:864:192:0", "c")
