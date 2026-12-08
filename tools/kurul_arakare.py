#!/usr/bin/env python3
"""Cosmic interstitials ("ara görüntüler") for a long episode, driven by bolumler/<kod>/arakare.json.

  items: [{n, scene, t0, t1 (seconds from the scene start), kind a|b|c, type video|image, id (SVS-NNNN), url, start_s (video), zoom (video, optional: centre zoom for a small planet),
           crop [x,y,w,h] | null, motion zoom_in|zoom_out|pan_left|pan_right, credit, licence, label | null, mars bool}]

  python3 tools/kurul_arakare.py <kod> hazirla   download the NASA/SVS sources into kaynak/arakare/ and cut/crop them into assets/arakare/
  python3 tools/kurul_arakare.py <kod> dogrula  verify every source file against its URL (size); uygula runs it first and aborts on mismatch
  python3 tools/kurul_arakare.py <kod> tablo     print the approval table (time, type, source id, spoken sentence, licence note)
  python3 tools/kurul_arakare.py <kod> uygula    add `inserts` to projects/<kod>/render_props.json (+ copy the files to the public dir)
  python3 tools/kurul_arakare.py <kod> kredi     append the interstitial credits to bolumler/<kod>/credits.txt and KAYNAKLAR.md

The inserts are drawn by remotion-composer/src/RebelEpisode.tsx over the scene's own picture; the narration track and the
total duration are not touched. `uygula` is also called by tools/kurul_render_props.py when arakare.json exists."""
import json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _dir(kod):
    return os.path.join(ROOT, "bolumler", kod)


def _items(kod):
    p = os.path.join(_dir(kod), "arakare.json")
    return json.load(open(p, encoding="utf-8"))["items"] if os.path.exists(p) else []


def _ham(kod, it):
    ext = os.path.splitext(it["url"])[1].lower()
    return os.path.join(_dir(kod), "kaynak", "arakare", f"ham_{it['n']:02d}{ext}")


def _out(kod, it):
    return os.path.join(_dir(kod), "assets", "arakare", f"ins_{it['n']:02d}." + ("mp4" if it["type"] == "video" else "jpg"))


def _best_window(im, esik=22):
    """Largest 16:9 window with no near-black border (for stills with black margins)."""
    a = np.asarray(im.convert("L"))
    k = max(1, min(a.shape) // 200)
    ok = (a[::k, ::k] > esik).astype(np.int32)
    H, W = ok.shape
    S = np.pad(ok.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    for w in range(W, 20, -1):
        h = int(round(w * 9 / 16))
        if h > H:
            continue
        sums = S[h:, w:] - S[:-h, w:] - S[h:, :-w] + S[:-h, :-w]
        ys, xs = np.nonzero(sums >= 0.97 * w * h)
        if len(xs):
            i = np.argmin(np.abs(xs + w / 2 - W / 2) + 0.5 * np.abs(ys + h / 2 - H / 2))
            return int(xs[i]) * k, int(ys[i]) * k, w * k, h * k
    return None


def hazirla(kod):
    os.makedirs(os.path.join(_dir(kod), "kaynak", "arakare"), exist_ok=True)
    os.makedirs(os.path.join(_dir(kod), "assets", "arakare"), exist_ok=True)
    for it in _items(kod):
        ham, out = _ham(kod, it), _out(kod, it)
        if not os.path.exists(ham) or os.path.getsize(ham) < 1000:
            subprocess.run(["curl", "-s", "-L", "-m", "600", "-A", "Mozilla/5.0", "-o", ham, it["url"]], check=True)
        if it["type"] == "video":
            dur = it["t1"] - it["t0"] + 0.8
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{it['start_s']}", "-t", f"{dur:.2f}", "-i", ham, "-an",
                            "-vf", (f"scale={int(1920 * it.get('zoom', 1))}:{int(1080 * it.get('zoom', 1))}:force_original_aspect_ratio=increase,crop=1920:1080,fps=30"), "-c:v", "libx264", "-crf", "17",
                            "-preset", "fast", "-pix_fmt", "yuv420p", out], check=True)
        else:
            im = Image.open(ham).convert("RGB")
            c = it.get("crop")
            if c == "AUTO":
                c = _best_window(im)
            if c:
                x, y, w, h = c
                im = im.crop((x, y, x + w, y + h))
            # centre-crop to 16:9
            w, h = im.size
            if w * 9 > h * 16:
                nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
            else:
                nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
            if im.width > 3200:
                im = im.resize((3200, 1800), Image.LANCZOS)
            im.save(out, quality=92)
        print(f"{it['n']:2d} sahne {it['scene']:2d} {it['id']:10s} → {os.path.relpath(out, ROOT)}")


def dogrula(kod):
    """Source identity check before any render: every file in kaynak/arakare must be exactly the file its URL serves
    (size = Content-Length of the URL) and the cut in assets/arakare must be newer than that source. A stale cache stops the render."""
    bad = []
    for it in _items(kod):
        ham, out = _ham(kod, it), _out(kod, it)
        if not os.path.exists(ham):
            bad.append(f"#{it['n']} {it['id']}: ham dosya yok"); continue
        if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(ham) - 1:
            bad.append(f"#{it['n']} {it['id']}: kesilmiş dosya kaynaktan eski/yok (hazirla çalıştır)")
        r = subprocess.run(["curl", "-sIL", "-m", "60", "-A", "Mozilla/5.0", it["url"]], capture_output=True, text=True)
        cl = [int(l.split()[1]) for l in r.stdout.lower().splitlines() if l.startswith("content-length:") and l.split()[1].isdigit()]
        if not cl:
            bad.append(f"#{it['n']} {it['id']}: URL doğrulanamadı (ağ?) {it['url']}")
        elif cl[-1] != os.path.getsize(ham):
            bad.append(f"#{it['n']} {it['id']}: BAYAT/YANLIŞ KAYNAK — dosya {os.path.getsize(ham)} B, URL {cl[-1]} B ({it['url']})")
    if bad:
        sys.exit("ARA GÖRÜNTÜ KAYNAK DOĞRULAMA BAŞARISIZ — render durdu:\n  " + "\n  ".join(bad))
    print(f"KAYNAK DOĞRULAMA: {len(_items(kod))} ara görüntü kaynağı URL ile eşleşti")


def uygula(kod, props=None, pub=None, save=True):
    """Attach `inserts` to the scenes of the render props and copy the prepared files into the public dir."""
    pp = os.path.join(ROOT, "projects", kod, "render_props.json")
    if props is None:
        props = json.load(open(pp, encoding="utf-8"))
    if pub is None:
        pub = os.path.join(ROOT, "projects", kod, "assets", "public")
    dogrula(kod)
    os.makedirs(os.path.join(pub, "arakare"), exist_ok=True)
    by = {int(s["id"]): s for s in props["scenes"]}
    for s in props["scenes"]:
        s["inserts"] = None
    for it in _items(kod):
        s = by[int(it["scene"])]
        assert 0 <= it["t0"] and it["t1"] <= s["duration_s"] + 1e-6, f"ara görüntü {it['n']} sahne {s['id']} süresini aşıyor"
        assert 3.0 <= it["t1"] - it["t0"] <= 5.0, f"ara görüntü {it['n']}: 3-5 sn değil"
        src = _out(kod, it)
        if not os.path.exists(src):
            sys.exit(f"yok: {src} (önce: kurul_arakare.py {kod} hazirla)")
        name = os.path.basename(src)
        shutil.copy(src, os.path.join(pub, "arakare", name))
        d = {"t0": it["t0"], "t1": it["t1"], "kind": it["type"], "src": f"arakare/{name}", "credit": it["credit"], "label": it.get("label"), "label_px": it.get("label_px")}
        if it["type"] == "image":
            d["motion"] = it.get("motion", "zoom_in")
        s.setdefault("inserts", None)
        s["inserts"] = (s["inserts"] or []) + [d]
    _recrops(props)
    if save:
        json.dump(props, open(pp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"ARA GÖRÜNTÜ: {len(_items(kod))} parça → {pp}")
    return props


# different crops (zoom z, centre cx/cy as fractions) of the scene's OWN picture, cycled per scene
_RECROPS = [(1.7, 0.30, 0.42), (1.6, 0.72, 0.58), (1.85, 0.52, 0.34), (1.65, 0.25, 0.66), (1.75, 0.78, 0.40)]


# hand-picked, clearly different crops (t0, t1, zoom, cx, cy) for scenes where the generic cycle looked too alike
_RECROP_OVERRIDE = {
    16: [(2.4, 4.7, 2.3, 0.22, 0.30), (4.7, 7.0, 2.3, 0.80, 0.78)],
    57: [(3.2, 6.2, 1.9, 0.74, 0.45), (6.2, 9.4, 1.5, 0.25, 0.62)],
    58: [(2.6, 4.8, 2.4, 0.20, 0.72), (4.8, 7.0, 2.4, 0.82, 0.28)],
}


def _override(s, parts):
    d = float(s["duration_s"])
    for k, (a, b, z, cx, cy) in enumerate(parts):
        b = min(b, d)
        ins = {"t0": a, "t1": b, "same": True, "crop": {"z": z, "cx": cx, "cy": cy}, "motion": "pan_left" if k % 2 else "pan_right",
               "credit": "", "label": None, "label_px": None}
        if s.get("video"):
            ins.update({"kind": "video", "src": s["video"]["src"], "start_s": round(a, 3)})
        else:
            ins.update({"kind": "image", "src": s["src"]})
        s["inserts"] = (s.get("inserts") or []) + [ins]


def _recrops(props, max_hold=4.0):
    """No picture stays unchanged for more than ~4 s: every stretch of a still scene that is longer than 4.2 s (outside the
    cosmic interstitials) is cut into parts of at most ~3.8 s; the first part keeps the full frame, the following parts cross-fade
    to a different, tighter crop of the same picture with its own slow drift. No new picture, no new credit."""
    import math
    for s in props["scenes"]:
        if int(s["id"]) in _RECROP_OVERRIDE and not s.get("dim"):
            _override(s, _RECROP_OVERRIDE[int(s["id"])])
            continue
        if s.get("video") or s.get("procedural") or s.get("graphic") or not s.get("src") or s.get("dim"):
            continue
        d = float(s["duration_s"])
        busy = sorted((i["t0"], i["t1"]) for i in (s.get("inserts") or []))
        free, t = [], 0.0
        for a, b in busy:
            if a > t:
                free.append((t, a))
            t = max(t, b)
        if t < d:
            free.append((t, d))
        k = 0
        for a, b in free:
            L = b - a
            if L <= 4.2 or (a == 0.0 and L <= 4.5 and False):
                continue
            n = math.ceil(L / 3.8)
            seg = L / n
            for j in range(1, n):
                z, cx, cy = _RECROPS[(k + int(s["id"])) % len(_RECROPS)]
                k += 1
                if (s.get("w") or 9999) < 1400:
                    z = min(z, 1.35)
                s["inserts"] = (s.get("inserts") or []) + [{
                    "t0": round(a + j * seg, 3), "t1": round(b if j == n - 1 else a + (j + 1) * seg, 3), "kind": "image",
                    "src": s["src"], "same": True, "crop": {"z": z, "cx": cx, "cy": cy},
                    "motion": "pan_left" if (k % 2) else "pan_right", "credit": "", "label": None, "label_px": None}]


def _narr(kod):
    pr = json.load(open(os.path.join(_dir(kod), "production.json"), encoding="utf-8"))
    return {int(s["id"]): s.get("narration", "") for s in pr["scenes"]}


def tablo(kod):
    props = json.load(open(os.path.join(ROOT, "projects", kod, "render_props.json"), encoding="utf-8"))
    st = {int(s["id"]): s["start_s"] for s in props["scenes"]}
    nar = _narr(kod)
    print("| # | Video zamanı | Tür | Kaynak kimliği | O anda anlatılan cümle | Lisans notu | Etiket |\n|---|---|---|---|---|---|---|")
    for it in _items(kod):
        a, b = st[int(it["scene"])] + it["t0"], st[int(it["scene"])] + it["t1"]
        f = lambda x: f"{int(x // 60)}:{x % 60:04.1f}"
        print(f"| {it['n']} | {f(a)}–{f(b)} ({b - a:.1f} sn) | {it['kind']}{' (Mars)' if it.get('mars') else ''} | {it['id']} | S{it['scene']}: “{nar[int(it['scene'])]}” | {it['licence']} | {it.get('label') or it.get('label_note') or '—'} |")


def kredi(kod):
    d = _dir(kod)
    lines = ["", "INTERSTITIALS (cosmic cut-ins, NASA / SVS / STScI):"]
    for it in _items(kod):
        lines.append(f"- {it['credit']} — {it['id']} ({it['page']}){' [' + it['label'] + ']' if it.get('label') else ''}")
    txt = "\n".join(lines) + "\n"
    for name in ("credits.txt", "KAYNAKLAR.md"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            s = open(p, encoding="utf-8").read()
            if "INTERSTITIALS (cosmic cut-ins" in s:
                s = s[:s.index("\nINTERSTITIALS (cosmic cut-ins")] + "\n"
            open(p, "w", encoding="utf-8").write(s.rstrip("\n") + "\n" + txt)
    print("KREDİ: credits.txt ve KAYNAKLAR.md güncellendi")


if __name__ == "__main__":
    kod, cmd = sys.argv[1], sys.argv[2]
    {"hazirla": hazirla, "dogrula": dogrula, "tablo": tablo, "uygula": uygula, "kredi": kredi}[cmd](kod)
