"""Render edilmiş bütün 3B karelerin ölçümü, sahne sahne. luma_bolum.py <çalışma klasörü> [adım=3]"""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
W = sys.argv[1]; st = int(sys.argv[2]) if len(sys.argv) > 2 else 3
def f(a):
    i, n = a; p = f"{W}/k/{n:05d}.jpg"
    if not os.path.exists(p): return None
    im = Image.open(p); im.draft("L", (480, 270)); x = np.asarray(im.convert("L")); return i, n, x.mean(), np.percentile(x, 10)
if __name__ == "__main__":
    J = [(s["id"], n) for s in json.load(open(f"{W}/bolum.json"))["sahneler"] if s["etiket"].startswith("3D VIS") and s["cekim"][0]["s"] not in ("klip", "foto") for n in range(s["f0"], s["f1"], st)]
    R = [r for r in Pool(4).map(f, J, 40) if r]; k = [r for r in R if r[2] < 60 or r[3] < 25]
    print(f"{len(R)}/{len(J)} 3B kare · en düşük ortalama {min(r[2] for r in R):.0f} · en düşük p10 {min(r[3] for r in R):.0f} · eşik altı {len(k)}")
    for i in sorted({r[0] for r in k}): q = [r for r in k if r[0] == i]; print("  sahne", i, len(q), "kare, örnek", q[0][1], round(q[0][2]), round(q[0][3]))
