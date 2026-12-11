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
Kontrast: her saniyedeki karenin luma standart sapması (0-255) ayrıca ölçülür ve raporlanır (ortalama, min, p10). Ama tüm karenin std'si
düz beyaz/gri ("cam gibi") kareyi yakalamaz (beyaz küre + siyah uzay zemini yüksek std verir; kalibrasyon seti std ile ayrılmıyor), bu yüzden
karar "doku" ile verilir: resim alanındaki (luma >= 30) komşu pikseller arası ortalama luma farkı. Gri/beyaz saniye (doygunluk < 0.10, alan >= 0.4)
olan videolarda bu saniyelerin p10 dokusu eşiğin altındaysa ya da "cam gibi" saniye (gri/beyaz ve doku < 5.4) sayısı sınırı aşarsa uyarılır (bölüm C-j).
Eşikler kanal/ayarlar.json: `short_first_frame_min_luma`, `short_mean_luma_min`, `short_p10_luma_min`, `short_p10_gray_texture_min`,
`short_max_glass_seconds`, `glass_min_area`, `glass_max_saturation`, `glass_max_texture`.

Uzun videolar (> `long_video_min_s` = 120 sn): 2 sn'de bir kare örneklenir ve `long_*` eşikleri kullanılır (cam gibi kare için sayı yerine
oransal üst sınır `long_max_glass_share`; kanal/ogrenilenler.md bölüm D). Shorts davranışı değişmez.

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


def sure_olc(video: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError as e:
        raise RuntimeError(f"süre okunamadı: {video}") from e


def ornekleme_adimi(sure_s: float) -> int:
    """Kısa videolar (Shorts) saniyede bir kare; `long_video_min_s` (120 sn) üstündeki uzun videolar 2 sn'de bir kare (süre ve hız makul kalsın)."""
    return int(ayar("long_sample_step_s", 2)) if sure_s > ayar("long_video_min_s", 120) else 1


def saniye_kareleri(video: str, adim: int = 1):
    """Videodan `adim` saniyede bir kare (t = 0, adim, 2*adim, ...) küçük RGB24 olarak: [(w, h, bytes)]. Shorts için adim=1."""
    w0, h0 = _boyut(video)
    w = SAMPLE_W
    h = max(2, int(round(w * h0 / w0 / 2)) * 2)
    fps = "1" if adim == 1 else f"1/{adim}"
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps},scale={w}:{h}:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError(f"kareler okunamadı: {video}: {r.stderr.decode(errors='replace').strip()}")
    n = w * h * 3
    return [(w, h, r.stdout[i:i + n]) for i in range(0, len(r.stdout) - n + 1, n)]


def luma_std(rgb: bytes) -> float:
    """Karenin kontrastı: BT.709 luma'nın standart sapması (0-255). Düz beyaz/gri ("cam gibi") kare ~0'a yakındır."""
    n = len(rgb) // 3
    if n == 0:
        raise ValueError("boş kare")
    y = [0.2126 * rgb[i] + 0.7152 * rgb[i + 1] + 0.0722 * rgb[i + 2] for i in range(0, n * 3, 3)]
    m = sum(y) / n
    return (sum((v - m) ** 2 for v in y) / n) ** 0.5


DARK_Y = 30  # resim alanı: luma >= 30 olan pikseller (siyah uzay zemini dışarıda kalır)


def kare_doku(w: int, h: int, rgb: bytes):
    """(doku, doygunluk, alan): resim alanındaki (luma >= 30) komşu pikseller arası ortalama mutlak luma farkı ("doku"/yerel kontrast, 0-255),
    resim alanı piksellerinin ortalama doygunluğu (0-1) ve resim alanının kare içindeki payı (0-1).
    Düz beyaz/gri ("cam gibi") kare: yüksek alan, doygunluk ~0, doku çok düşük. (Karenin tamamının luma std'si bunu yakalamaz: beyaz küre +
    siyah uzay zemini yüksek std verir.)"""
    n = w * h
    y = [0.2126 * rgb[i] + 0.7152 * rgb[i + 1] + 0.0722 * rgb[i + 2] for i in range(0, n * 3, 3)]
    fark = adet = 0
    for r in range(h):
        taban = r * w
        for c in range(w - 1):
            a, b = y[taban + c], y[taban + c + 1]
            if a >= DARK_Y and b >= DARK_Y:
                fark += abs(a - b)
                adet += 1
    for r in range(h - 1):
        taban = r * w
        for c in range(w):
            a, b = y[taban + c], y[taban + w + c]
            if a >= DARK_Y and b >= DARK_Y:
                fark += abs(a - b)
                adet += 1
    dolu = [i for i in range(n) if y[i] >= DARK_Y]
    sat = 0.0
    for i in dolu:
        sat += colorsys.rgb_to_hsv(rgb[3 * i] / 255.0, rgb[3 * i + 1] / 255.0, rgb[3 * i + 2] / 255.0)[1]
    return (fark / adet if adet else 0.0, sat / len(dolu) if dolu else 0.0, len(dolu) / n)


def cam_kare_mi(doku: float, doygunluk: float, alan: float) -> bool:
    """Düz beyaz/gri, dokusuz kare mi? Eşikler kanal/ayarlar.json (kalibrasyon: kanal/ogrenilenler.md C-j)."""
    return (alan >= ayar("glass_min_area", 0.4) and doygunluk < ayar("glass_max_saturation", 0.10)
            and doku < ayar("glass_max_texture", 5.4))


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
    sure = sure_olc(video)
    adim = ornekleme_adimi(sure)
    kareler = saniye_kareleri(video, adim)
    luma = [luma_hesapla(b) for _, _, b in kareler]
    kontrast = [luma_std(b) for _, _, b in kareler]
    doku_ = [kare_doku(w, h, b) for w, h, b in kareler]
    cam = [cam_kare_mi(*d) for d in doku_]
    gri_doku = [d[0] for d, c in zip(doku_, cam) if d[1] < ayar("glass_max_saturation", 0.10) and d[2] >= ayar("glass_min_area", 0.4)]
    ton = [tek_ton_orani(b) for _, _, b in kareler]
    kosu = en_uzun = 0
    for t in ton:
        kosu = kosu + 1 if t >= 0.6 else 0
        en_uzun = max(en_uzun, kosu)
    return {"kare_sayisi": len(kareler), "luma_ort": sum(luma) / len(luma), "luma_min": min(luma), "luma_p10": yuzdelik(luma, 10),
            "kontrast": kontrast, "kontrast_ort": sum(kontrast) / len(kontrast), "kontrast_min": min(kontrast),
            "kontrast_p10": yuzdelik(kontrast, 10),
            "doku": [d[0] for d in doku_], "doygunluk": [d[1] for d in doku_], "alan": [d[2] for d in doku_],
            "cam_sn": sum(cam), "cam_saniyeleri": [i * adim for i, c in enumerate(cam) if c],
            "adim_s": adim, "sure_s": sure, "uzun": adim > 1, "cam_pay": sum(cam) / len(cam),
            "gri_sn": len(gri_doku), "gri_doku_p10": yuzdelik(gri_doku, 10) if gri_doku else None,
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


def yontem_uyarilari(ilk: float, st) -> list:
    """Bölüm E-h renk dengesi: tek tonlu örnek payı, en uzun tek ton dizisi, ortalama ve ilk kare parlaklığı. Yalnızca UYARI (çıkış kodunu
    ve diğer kontrolleri etkilemez); eşikler henüz izleyici verisiyle doğrulanmadı (`method_thresholds_validated` false, kanal/ayarlar.json)."""
    m = []
    if ilk < ayar("method_min_first_frame_luma", 0.0):
        m.append(f"ilk kare luma {ilk:.1f} < {ayar('method_min_first_frame_luma', 0.0):g}")
    if not st:
        return m
    pay = st["tek_ton_sn"] / st["kare_sayisi"] if st["kare_sayisi"] else 0.0
    kosu_sn = st["tek_ton_en_uzun"] * st["adim_s"]
    if pay > ayar("method_onetone_max_share", 1.0):
        m.append(f"tek tonlu (turuncu/kahverengi) örnek payı %{100 * pay:.0f} > %{100 * ayar('method_onetone_max_share', 1.0):.0f}")
    if kosu_sn > ayar("method_onetone_max_run_s", 1e9):
        m.append(f"en uzun tek ton dizisi {kosu_sn} sn > {ayar('method_onetone_max_run_s', 1e9):g} sn")
    if st["luma_ort"] < ayar("method_min_mean_luma", 0.0):
        m.append(f"ortalama luma {st['luma_ort']:.1f} < {ayar('method_min_mean_luma', 0.0):g}")
    return m


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videolar", nargs="+")
    ap.add_argument("--min", type=float, default=None, help="ilk kare alt eşiği (varsayılan: kanal/ayarlar.json)")
    ap.add_argument("--png", default=None, help="0. kareyi bu klasöre PNG olarak da kaydet")
    ap.add_argument("--ilk-kare-only", action="store_true", help="yalnızca 0. kare kontrolü (tüm video istatistiği yok)")
    ap.add_argument("--tablo", action="store_true", help="yalnızca ölçüm tablosu yaz, eşik uygulama (kalibrasyon için)")
    a = ap.parse_args(argv)
    esik = a.min if a.min is not None else varsayilan_esik()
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
                      f"kont_ort {st['kontrast_ort']:.1f}\tkont_min {st['kontrast_min']:.1f}\tkont_p10 {st['kontrast_p10']:.1f}\t"
                      f"adim {st['adim_s']}\tkare {st['kare_sayisi']}\tcam_pay {st['cam_pay']:.3f}\t"
                      f"gri_sn {st['gri_sn']}\tgri_doku_p10 {('-' if st['gri_doku_p10'] is None else format(st['gri_doku_p10'], '.2f'))}\tcam_sn {st['cam_sn']}\t"
                      f"ton_ort {st['ton_ort']:.2f}\ttek_ton_sn {st['tek_ton_sn']}/{st['kare_sayisi']}\ten_uzun {st['tek_ton_en_uzun']}")
            else:
                print(f"{ad}\tilk {ilk:.1f}")
            continue
        uzun = bool(st and st["uzun"])
        # Shorts: short_* anahtarları (davranış değişmedi); uzun video (> long_video_min_s): long_* anahtarları (bölüm D)
        on = "long" if uzun else "short"
        if uzun and a.min is None:
            esik = ayar("long_first_frame_min_luma", esik)
        ort_min = ayar(f"{on}_mean_luma_min", 0.0)
        p10_min = ayar(f"{on}_p10_luma_min", 0.0)
        gri_min = ayar(f"{on}_p10_gray_texture_min", 0.0)
        cam_max = ayar("long_max_glass_share", 1.0) if uzun else ayar("short_max_glass_seconds", 1e9)
        sorunlar = []
        if ilk < esik:
            sorunlar.append(f"ilk kare çok koyu: luma {ilk:.1f} < {esik:g} (bölüm C-a / D)")
        if st:
            if st["luma_ort"] < ort_min:
                sorunlar.append(f"video ortalaması koyu: luma {st['luma_ort']:.1f} < {ort_min:g} (bölüm C-g)")
            if st["luma_p10"] < p10_min:
                sorunlar.append(f"en koyu %10'luk dilim çok koyu: p10 luma {st['luma_p10']:.1f} < {p10_min:g} (bölüm C-g)")
            if st["gri_doku_p10"] is not None and st["gri_doku_p10"] < gri_min:
                sorunlar.append(f"düz beyaz/gri, dokusuz kareler: gri/beyaz saniyelerin p10 kontrastı (doku) {st['gri_doku_p10']:.2f} < {gri_min:g} (bölüm C-j)")
            if uzun:
                if st["cam_pay"] > cam_max:
                    sorunlar.append(f"'cam gibi' kare payı %{100 * st['cam_pay']:.0f} ({st['cam_sn']}/{st['kare_sayisi']} örnek, en çok %{100 * cam_max:.0f}): "
                                    f"{st['cam_saniyeleri'][:12]} sn (bölüm C-j / D)")
            elif st["cam_sn"] > cam_max:
                sorunlar.append(f"{st['cam_sn']} 'cam gibi' saniye (düz beyaz/gri, dokusuz; en çok {cam_max:g}): {st['cam_saniyeleri']} (bölüm C-j)")
        bilgi = ""
        if st:
            bilgi = (f" · {'UZUN video, %d sn arayla örneklendi, %d kare' % (st['adim_s'], st['kare_sayisi']) if uzun else 'kısa video'} · ort {st['luma_ort']:.1f}, min {st['luma_min']:.1f}, p10 {st['luma_p10']:.1f} · kontrast(std) ort {st['kontrast_ort']:.1f}, min {st['kontrast_min']:.1f}, p10 {st['kontrast_p10']:.1f} · gri/beyaz {st['gri_sn']} sn, doku p10 {('-' if st['gri_doku_p10'] is None else format(st['gri_doku_p10'], '.2f'))}, cam gibi {st['cam_sn']} sn · tek ton: ort {st['ton_ort']:.2f}, "
                     f"{st['tek_ton_sn']}/{st['kare_sayisi']} {'örnek' if uzun else 'sn'} tek tonlu, en uzun dizi {st['tek_ton_en_uzun'] * st['adim_s']} sn (bilgi)")
        if sorunlar:
            kotu += 1
            print(f"UYARI: {ad} — " + "; ".join(sorunlar) + bilgi)
        else:
            print(f"GEÇTİ: {ad} — ilk kare luma {ilk:.1f} (eşik {esik:g}){bilgi}")
        for m in yontem_uyarilari(ilk, st):
            print(f"YÖNTEM-UYARISI (bölüm E-h, bloklamaz): {ad} — {m}")
    return 1 if kotu else 0


if __name__ == "__main__":
    sys.exit(main())
