#!/usr/bin/env python3
"""Post-process assets/ after `kurul.py indir`, driven by bolumler/<kod>/kirpmalar.json:
  crops:      {"scene": [x,y,w,h]}   explicit 16:9 window of `source` written over assets/scene_NNN.jpg
  auto:       [scene, ...]           largest 16:9 window of the scene's own asset that contains no black mosaic border
  trim:       {"scene": [l,t,r,b]}  fractions cut off the scene's asset (e.g. small data text)
  composites: {"scene": {"top": cand_id, "bottom": cand_id}}  two real photos stacked (each 1920x540) from the scene's candidates
Run order: indir -> kurul_kirp -> paketle. Usage: python3 tools/kurul_kirp.py <kod>"""
import json, os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
kod = sys.argv[1]
d = os.path.join("bolumler", kod)
cfg = json.load(open(os.path.join(d, "kirpmalar.json"), encoding="utf-8"))


def asset(sid):
    for ext in (".jpg", ".png"):
        p = os.path.join(d, "assets", f"scene_{int(sid):03d}{ext}")
        if os.path.exists(p):
            return p


def yaz(sid, im):
    out = os.path.join(d, "assets", f"scene_{int(sid):03d}.jpg")
    im.convert("RGB").save(out, quality=92)
    p = out[:-4] + ".png"
    if os.path.exists(p):
        os.remove(p)


def en_buyuk_16x9(im, esik=14):
    """Largest axis-aligned 16:9 rectangle with no near-black pixels (mosaic edges). Works on a 1/8 scale mask."""
    a = np.asarray(im.convert("RGB"))
    k = max(1, min(a.shape[0], a.shape[1]) // 160)
    g = a[::k, ::k].max(axis=2)
    ok = (g > esik).astype(np.int32)
    # drop thin dark specks (shadows) by treating a pixel as valid if most of its 3x3 neighbourhood is valid
    pad = np.pad(ok, 1)
    ok = (sum(pad[i:i + ok.shape[0], j:j + ok.shape[1]] for i in range(3) for j in range(3)) >= 8).astype(np.int32)
    H, W = ok.shape
    S = np.pad(ok.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    best = None
    for w in range(W, 20, -1):
        h = int(round(w * 9 / 16))
        if h > H:
            continue
        sums = S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]
        ys, xs = np.nonzero(sums == w * h)
        if len(xs):
            # prefer the window nearest the horizontal centre
            i = np.argmin(np.abs(xs + w / 2 - W / 2) + 0.5 * np.abs(ys + h / 2 - H / 2))
            best = (int(xs[i]) * k, int(ys[i]) * k, w * k, h * k)
            break
    return best


if cfg.get("crops"):
    src = Image.open(os.path.join(d, cfg["source"])).convert("RGB")
    for sid, v in cfg["crops"].items():
        name = cfg["source"]
        if isinstance(v, dict):
            name, v = v["src"], v["box"]
        if name == "@asset":
            s2 = Image.open(asset(sid)).convert("RGB")
        else:
            s2 = src if name == cfg["source"] else Image.open(os.path.join(d, name)).convert("RGB")
        x, y, w, h = v
        yaz(sid, s2.crop((x, y, x + w, y + h)))
        print(f"KIRPMA: sahne {sid} ← {name} [{x},{y},{w},{h}]")
for sid in cfg.get("auto", []):
    p = asset(sid)
    if not p or p.endswith(".mp4"):
        print(f"OTOMATİK KIRPMA atlandı: sahne {sid} (dosya yok/video)")
        continue
    im = Image.open(p).convert("RGB")
    b = en_buyuk_16x9(im)
    if not b:
        print(f"UYARI: sahne {sid} için siyah kenarsız 16:9 pencere bulunamadı")
        continue
    x, y, w, h = b
    yaz(sid, im.crop((x, y, x + w, y + h)))
    print(f"OTOMATİK KIRPMA: sahne {sid} {im.size} → [{x},{y},{w},{h}]" + ("  UYARI: dar (<1280 px)" if w < 1280 else ""))
for sid, (l, tp, r, b) in cfg.get("trim", {}).items():  # fractional trims (left, top, right, bottom) of the scene's own asset, e.g. baked-in data text
    im = Image.open(asset(sid)).convert("RGB")
    W, H = im.size
    yaz(sid, im.crop((int(l * W), int(tp * H), int(W - r * W), int(H - b * H))))
    print(f"TRIM: sahne {sid} [{l},{tp},{r},{b}]")
for sid, c in cfg.get("composites", {}).items():
    meta = json.load(open(os.path.join(d, "adaylar", f"scene_{int(sid):03d}", "meta.json"), encoding="utf-8"))
    ims = []
    for key in ("top", "bottom"):
        cand = next(x for x in meta["candidates"] if x["nasa_id"] == c[key])
        f = os.path.join(d, "kaynak", c[key] + ".jpg")
        if not os.path.exists(f):
            sys.exit(f"yok: {f} (kurul_ekle/indirme ile kaynak/ içine koyun)")
        im = Image.open(f).convert("RGB")
        t = im.resize((1920, int(im.height * 1920 / im.width)), Image.LANCZOS)
        y = max(0, (t.height - 540) // 2)
        ims.append(t.crop((0, y, 1920, y + 540)) if t.height >= 540 else t.resize((1920, 540)))
    out = Image.new("RGB", (1920, 1080))
    out.paste(ims[0], (0, 0)); out.paste(ims[1], (0, 540))
    yaz(sid, out)
    print(f"KOMPOZİT: sahne {sid} = {c['top']} (üst) + {c['bottom']} (alt)")
