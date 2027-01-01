"""Her 3B karenin parlaklığı: ortalama >= 60, piksel p10 >= 25 (kanal eşikleri). luma3b.py <kare klasörü> <ilk> <son> [adım]"""
import sys, os
from multiprocessing import Pool
import numpy as np
from PIL import Image
d, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
def f(i):
    p = next((q for q in (f"{d}/{i:05d}.jpg", f"{d}/{i:04d}.jpg") if os.path.exists(q)), None)
    if not p: return i, None, None
    x = np.asarray(Image.open(p).convert("L").resize((480, 270))); return i, x.mean(), np.percentile(x, 10)
if __name__ == "__main__":
    R = Pool(4).map(f, range(a, b + 1, st)); E = [r for r in R if r[1] is None]; R = [r for r in R if r[1] is not None]
    k = [r for r in R if r[1] < 60 or r[2] < 25]; mi = min(R, key=lambda r: r[1]); pi = min(R, key=lambda r: r[2])
    print(f"{len(R)} kare, eksik {len(E)} · en düşük ortalama {mi[1]:.0f} (kare {mi[0]}) · en düşük p10 {pi[2]:.0f} (kare {pi[0]}) · eşik altı {len(k)}")
    for r in k[:12]: print("  ALTINDA", r[0], round(r[1]), round(r[2]))
