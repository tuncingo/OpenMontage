"""Bir partinin her sahnesinden örnek kareler: render + parlaklık ölçümü + küçük resim sayfası.
parti.py <çalışma klasörü> <sahne,sahne,...> [sahne başına kare=3] [çıktı.jpg]"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
W, ids = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 3; out = sys.argv[4] if len(sys.argv) > 4 else f"{W}/../P.jpg"
S = {s["id"]: s for s in json.load(open(f"{W}/bolum.json"))["sahneler"]}; F = [(i, S[i]["f0"] + int((S[i]["f1"] - S[i]["f0"] - 1) * k)) for i in ids for k in ([.12, .5, .93] if n == 3 else [(j + .5) / n for j in range(n)])]
B = os.path.dirname(os.path.abspath(__file__)); env = {**os.environ, "NODE_PATH": subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()}
fr = [str(f) for _, f in F]; m = (len(fr) + 3) // 4
def g(j): return subprocess.run(["node", f"{B}/render.js", W, ",".join(fr[j * m:(j + 1) * m]) + ","[:0]], capture_output=True, text=True, env=env).stdout if fr[j * m:(j + 1) * m] else ""
with ThreadPoolExecutor(4) as e: print("".join(x for x in e.map(g, range(4)) if "HATA" in x or "KONSOL" in x) or "hata yok")
sut = n * (2 if n == 3 else 1); K = 420; Y = Image.new("RGB", (K * sut, 236 * -(-len(F) // sut))); kotu = []
for j, (i, f) in enumerate(F):
    im = Image.open(f"{W}/k/{f:05d}.jpg"); x = np.asarray(im.convert("L").resize((480, 270))); o, p = x.mean(), np.percentile(x, 10)
    if o < 60 or p < 25: kotu.append(f"{i}@{f}: {o:.0f}/{p:.0f}")
    Y.paste(im.resize((K, 236), Image.LANCZOS), (K * (j % sut), 236 * (j // sut)))
Y.save(out, quality=90); print(len(F), "kare · eşik altı (ortalama<60 ya da p10<25):", kotu or "yok")
