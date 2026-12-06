#!/usr/bin/env python3
"""Rebel Minds: Cosmos — ilk kare parlaklık kontrolü (Shorts).

Kanal verisi (kanal/ogrenilenler.md, bölüm C): ilk karesi koyu olan Short kaydırılıyor. Bu araç bir videonun 0. karesini
ffmpeg ile çıkarır ve ortalama parlaklığı (BT.709 luma, 0-255) ölçer; eşiğin altındakini uyarır.

Eşik kanal/ayarlar.json → `short_first_frame_min_luma` (kalibrasyon: kanal/ogrenilenler.md, bölüm C). Ölçüm yalnızca ffmpeg ve
Python standart kütüphanesiyle yapılır (numpy/PIL gerekmez).

İkinci kontrol (tüm video): her saniyede bir kare alınır; kare başına ortalama luma ölçülür ve videonun ortalaması, en düşüğü ve
10. yüzdeliği (p10) raporlanır. Ara sahnelerin koyu kalması (kanal/ogrenilenler.md, bölüm C-g) böyle yakalanır. Ayrıca bilgi
amaçlı "tek ton oranı": karedeki dolu (V>=0.15) piksellerin turuncu/kahverengi ton aralığındaki (hue 10-55°, doygunluk >= 0.25)
yüzdesi; oranı >= 0.6 olan saniyeler "tek tonlu" sayılır ve en uzun ardışık dizisi raporlanır (eşik değil, çeşitlilik göstergesi).
Eşikler kanal/ayarlar.json: `short_first_frame_min_luma`, `short_mean_luma_min`, `short_p10_luma_min`.

Kullanım:
  python3 tools/kurul_luma.py <video.mp4> [<video2.mp4> ...] [--min 52] [--png out_dir] [--ilk-kare-only] [--tablo]
Çıkış kodu: tüm videolar tüm eşikleri geçerse 0, geçmeyen varsa 1.
"""
from __future__ import annotations

import argparse
import colorsys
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


def ayar(anahtar: str, varsayilan: float) -> float:
    try:
        with open(os.path.join(ROOT, "kanal", "ayarlar.json"), encoding="utf-8") as f:
            return float(json.load(f)[anahtar])
    except (OSError, KeyError, ValueError):
        return varsayilan


def _boyut(video: str):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", video],
                       capture_output=True, text=True)
    try:
        w, h = r.stdout.strip().split("x")[:2]
        return int(w), int(h)
    except ValueError as e:
        raise RuntimeError(f"video boyutu okunamadı: {video}") from e


def saniye_kareleri(video: str):
    """Videodan saniyede bir kare (t = 0, 1, 2, ...) küçük RGB24 olarak: [(w, h, bytes)]"""
    w0, h0 = _boyut(video)
    w = SAMPLE_W
    h = max(2, int(round(w * h0 / w0 / 2)) * 2)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps=1,scale={w}:{h}:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"kareler okunamadı: {video}: {r.stderr.decode(errors='replace').strip()}")
    n = w * h * 3
    return [(w, h, r.stdout[i:i + n]) for i in range(0, len(r.stdout) - n + 1, n)]


def tek_ton_orani(rgb: bytes) -> float:
    """Dolu piksellerin (V >= 0.15) turuncu/kahverengi aralığındaki (hue 10-55 derece, doygunluk >= 0.25) oranı. Her ikinci piksel örneklenir."""
    toplam = turuncu = 0
    for i in range(0, len(rgb) - 2, 6):
        r, g, b = rgb[i] / 255.0, rgb[i + 1] / 255.0, rgb[i + 2] / 255.0
        h, sat, v = colorsys.rgb_to_hsv(r, g, b)
        if v < 0.15:
            continue
        toplam += 1
        if sat >= 0.25 and 10 / 360 <= h <= 55 / 360:
            turuncu += 1
    return turuncu / toplam if toplam else 0.0


def yuzdelik(degerler, p: float) -> float:
    d = sorted(degerler)
    if len(d) == 1:
        return d[0]
    k = (len(d) - 1) * p / 100.0
    a = int(k)
    b = min(a + 1, len(d) - 1)
    return d[a] + (d[b] - d[a]) * (k - a)


def video_istatistik(video: str) -> dict:
    """Tüm video: saniyede bir kare; luma ortalaması/min/p10, tek ton oranı ve tek tonlu saniyelerin en uzun dizisi."""
    kareler = saniye_kareleri(video)
    luma = [luma_hesapla(b) for _, _, b in kareler]
    ton = [tek_ton_orani(b) for _, _, b in kareler]
    kosu = en_uzun = 0
    for t in ton:
        kosu = kosu + 1 if t >= 0.6 else 0
        en_uzun = max(en_uzun, kosu)
    return {"kare_sayisi": len(kareler), "luma_ort": sum(luma) / len(luma), "luma_min": min(luma), "luma_p10": yuzdelik(luma, 10),
            "ton_ort": sum(ton) / len(ton), "tek_ton_sn": sum(1 for t in ton if t >= 0.6), "tek_ton_en_uzun": en_uzun,
            "luma": luma, "ton": ton}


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
    ap.add_argument("--min", type=float, default=None, help="ilk kare alt eşiği (varsayılan: kanal/ayarlar.json)")
    ap.add_argument("--png", default=None, help="0. kareyi bu klasöre PNG olarak da kaydet")
    ap.add_argument("--ilk-kare-only", action="store_true", help="yalnızca 0. kare kontrolü (tüm video istatistiği yok)")
    ap.add_argument("--tablo", action="store_true", help="yalnızca ölçüm tablosu yaz, eşik uygulama (kalibrasyon için)")
    a = ap.parse_args(argv)
    esik = a.min if a.min is not None else varsayilan_esik()
    ort_min = ayar("short_mean_luma_min", 0.0)
    p10_min = ayar("short_p10_luma_min", 0.0)
    kotu = 0
    for v in a.videolar:
        ad = os.path.basename(v)
        try:
            ilk = ilk_kare_luma(v)
            st = None if a.ilk_kare_only else video_istatistik(v)
        except (RuntimeError, ValueError) as e:
            print(f"HATA: {e}")
            kotu += 1
            continue
        if a.png:
            ilk_kareyi_kaydet(v, os.path.join(a.png, os.path.splitext(ad)[0] + "_ilk_kare.png"))
        if a.tablo:
            if st:
                print(f"{ad}\tilk {ilk:.1f}\tort {st['luma_ort']:.1f}\tmin {st['luma_min']:.1f}\tp10 {st['luma_p10']:.1f}\t"
                      f"ton_ort {st['ton_ort']:.2f}\ttek_ton_sn {st['tek_ton_sn']}/{st['kare_sayisi']}\ten_uzun {st['tek_ton_en_uzun']}")
            else:
                print(f"{ad}\tilk {ilk:.1f}")
            continue
        sorunlar = []
        if ilk < esik:
            sorunlar.append(f"ilk kare çok koyu: luma {ilk:.1f} < {esik:g} (bölüm C-a)")
        if st:
            if st["luma_ort"] < ort_min:
                sorunlar.append(f"video ortalaması koyu: luma {st['luma_ort']:.1f} < {ort_min:g} (bölüm C-g)")
            if st["luma_p10"] < p10_min:
                sorunlar.append(f"en koyu %10'luk dilim çok koyu: p10 luma {st['luma_p10']:.1f} < {p10_min:g} (bölüm C-g)")
        bilgi = ""
        if st:
            bilgi = (f" · ort {st['luma_ort']:.1f}, min {st['luma_min']:.1f}, p10 {st['luma_p10']:.1f} · tek ton: ort {st['ton_ort']:.2f}, "
                     f"{st['tek_ton_sn']}/{st['kare_sayisi']} sn tek tonlu, en uzun dizi {st['tek_ton_en_uzun']} sn (bilgi)")
        if sorunlar:
            kotu += 1
            print(f"UYARI: {ad} — " + "; ".join(sorunlar) + bilgi)
        else:
            print(f"GEÇTİ: {ad} — ilk kare luma {ilk:.1f} (eşik {esik:g}){bilgi}")
    return 1 if kotu else 0


if __name__ == "__main__":
    sys.exit(main())
