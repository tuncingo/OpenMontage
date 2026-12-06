#!/usr/bin/env python3
"""Rebel Minds: Cosmos — ilk kare parlaklık kontrolü (Shorts).

Kanal verisi (kanal/ogrenilenler.md, bölüm C): ilk karesi koyu olan Short kaydırılıyor. Bu araç bir videonun 0. karesini
ffmpeg ile çıkarır ve ortalama parlaklığı (BT.709 luma, 0-255) ölçer; eşiğin altındakini uyarır.

Eşik kanal/ayarlar.json → `short_first_frame_min_luma` (kalibrasyon: kanal/ogrenilenler.md, bölüm C). Ölçüm yalnızca ffmpeg ve
Python standart kütüphanesiyle yapılır (numpy/PIL gerekmez).

Kullanım:
  python3 tools/kurul_luma.py <video.mp4> [<video2.mp4> ...] [--min 50] [--png out_dir]
Çıkış kodu: tüm videolar eşiği geçerse 0, geçmeyen varsa 1.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

ROOT = os.environ.get("KURUL_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_W = 108  # ölçüm için küçültülmüş genişlik (alan ortalaması; hız için)


def varsayilan_esik() -> float:
    try:
        with open(os.path.join(ROOT, "kanal", "ayarlar.json"), encoding="utf-8") as f:
            return float(json.load(f)["short_first_frame_min_luma"])
    except (OSError, KeyError, ValueError):
        return 50.0


def luma_hesapla(rgb: bytes) -> float:
    """Ham RGB24 baytlarından BT.709 ortalama luma (0-255)."""
    n = len(rgb) // 3
    if n == 0:
        raise ValueError("boş kare")
    r = sum(rgb[0::3])
    g = sum(rgb[1::3])
    b = sum(rgb[2::3])
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) / n


def kare_rgb(path: str, sure_s: float = 0.0) -> bytes:
    """Videonun (ya da görselin) `sure_s`. saniyesindeki karesini küçük RGB24 olarak döndürür."""
    komut = ["ffmpeg", "-v", "error"] + (["-ss", f"{sure_s:.3f}"] if sure_s > 0 else []) + ["-i", path, "-frames:v", "1",
             "-vf", f"scale={SAMPLE_W}:-2:flags=area,format=rgb24", "-f", "rawvideo", "-"]
    r = subprocess.run(komut, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"kare okunamadı: {path}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout


def ilk_kare_luma(video: str) -> float:
    return luma_hesapla(kare_rgb(video, 0.0))


def gorsel_luma(path: str) -> float:
    """Bir fotoğrafın ya da klibin ilk karesinin ortalama luma değeri."""
    return luma_hesapla(kare_rgb(path, 0.0))


def ilk_kareyi_kaydet(video: str, png: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(png)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-frames:v", "1", png], check=True)
    return png


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videolar", nargs="+")
    ap.add_argument("--min", type=float, default=None, help="alt eşik (varsayılan: kanal/ayarlar.json)")
    ap.add_argument("--png", default=None, help="0. kareyi bu klasöre PNG olarak da kaydet")
    a = ap.parse_args(argv)
    esik = a.min if a.min is not None else varsayilan_esik()
    kotu = 0
    for v in a.videolar:
        try:
            deger = ilk_kare_luma(v)
        except (RuntimeError, ValueError) as e:
            print(f"HATA: {e}")
            kotu += 1
            continue
        ad = os.path.basename(v)
        if a.png:
            ilk_kareyi_kaydet(v, os.path.join(a.png, os.path.splitext(ad)[0] + "_ilk_kare.png"))
        if deger >= esik:
            print(f"GEÇTİ: {ad} — ilk kare luma {deger:.1f} (eşik {esik:g})")
        else:
            kotu += 1
            print(f"UYARI: {ad} — ilk kare çok koyu: luma {deger:.1f} < {esik:g}. Parlak bir ilk sahne seç ya da karartmayı azalt "
                  f"(kanal/ogrenilenler.md, bölüm C-a).")
    return 1 if kotu else 0


if __name__ == "__main__":
    sys.exit(main())
