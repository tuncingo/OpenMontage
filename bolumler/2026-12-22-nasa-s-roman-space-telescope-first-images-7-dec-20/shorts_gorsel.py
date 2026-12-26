#!/usr/bin/env python3
"""Shorts görselleri: kaynak/ altındaki NASA dosyalarından assets/ek/ üretir ve shorts_plani.json'a
visual_beats + gorsel_plan (+ Short 1 için deneme öğeleri) yazar. Kullanım (depo kökünden):
  python3 bolumler/<kod>/shorts_gorsel.py
Süreler projects/<kod>/render_props_short<n>.json'dan alınır (önce: kurul_shorts.py <kod> --props-only)."""
import json
import os
import subprocess

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(D))
KOD = os.path.basename(D)
K, EK = D + "/kaynak/", D + "/assets/ek/"
os.makedirs(EK, exist_ok=True)

STD = "NASA, STScI, Caltech/IPAC"
TUR_KREDI = STD  # uzun atıflar açıklamada
LAB = "NASA Goddard/CI Lab"
LMC_KREDI = STD

# dikey fotoğraflar: ad -> (kaynak, merkez x, merkez y, yükseklik payı)
FOTO = {
    "mw_mavi": ("mwb", .56, .10, .17), "mw_cekirdek": ("mwb", .40, .63, .24), "mw_toz": ("mwb", .76, .36, .18),
    "mw_bati": ("mwb", .20, .48, .18), "mw_yildiz": ("mwb", .62, .80, .18), "mw_kahve": ("mwb", .33, .28, .18),
    "car_sutun": ("car", .22, .55, .62), "car_mavi": ("car", .50, .30, .55), "car_kizil": ("car", .76, .52, .62),
    "car_bati": ("car", .36, .42, .55),
    "ori_merkez": ("ori", .52, .50, .42), "ori_ust": ("ori", .58, .36, .34), "ori_alt": ("ori", .42, .74, .36),
    "ori_bati": ("ori", .40, .50, .34), "ori_dogu": ("ori", .76, .62, .36),
    "lmc_bar": ("lmc", .64, .50, .52), "lmc_bulut": ("lmc", .43, .66, .52), "lmc_sol": ("lmc", .24, .46, .52),
    "lmc_orta": ("lmc", .54, .36, .52),
}
# 16:9 NASA turu klipleri (gerçek görüntü üzerinde kamera hareketi): ad -> (kaynak, başlangıç sn)
KLIP = {
    "gc_a": ("gc_tur", 53.0), "gc_b": ("gc_tur", 38.0), "car_a": ("car_tur", 6.0), "car_b": ("car_tur", 22.0),
    "car_c": ("car_tur", 34.0), "ori_a": ("ori_tur", 17.0), "ori_b": ("ori_tur", 30.0), "ori_c": ("ori_tur", 8.0),
}
# NASA animasyonu / veri klibi, parlak bir NASA görüntüsü üstünde bizim yerleşimimiz: ad -> (klip, başlangıç, kırp, arka plan)
BILESIK = {
    "rogue_a": ("rogue", 0.0, "iw*0.86:ih*0.62:iw*0.02:ih*0.19", "car_mavi"),
    "rogue_b": ("rogue", 5.0, "iw*0.86:ih*0.62:iw*0.02:ih*0.19", "ori_ust"),
    "bh_a": ("bh", 1.0, "iw*0.86:ih*0.62:iw*0.02:ih*0.19", "car_kizil"),
    "lmc_a": ("lmc", 0.0, "676:676:830:114", "lmc_bar"),
    "lmc_acilis": ("lmc", 9.0, "338:338:999:287", "lmc_bulut"),  # kırpışan yıldız ortada, 2x hız
    "lmc_b": ("lmc", 8.0, "676:676:830:114", "lmc_bulut"),
    "lmc_c": ("lmc", 20.0, "676:676:830:114", "lmc_orta"),
}


def foto_yap():
    for ad, (k, cx, cy, hp) in FOTO.items():
        im = Image.open(f"{K}{k}.jpg").convert("RGB")
        h = im.height * hp
        w = h * 1400 / 2300
        x = min(max(im.width * cx - w / 2, 0), im.width - w)
        y = min(max(im.height * cy - h / 2, 0), im.height - h)
        cikti = im.crop((int(x), int(y), int(x + w), int(y + h))).resize((1400, 2300), Image.LANCZOS)
        if k == "lmc":  # koyu yıldız alanı: yalnızca aydınlatma (gamma), renk ya da içerik değişmez
            cikti = cikti.point(lambda v: round(255 * (v / 255) ** 0.68))
        cikti.save(f"{EK}s_{ad}.jpg", quality=92)


def ffmpeg(*a):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True)


def klip_yap():
    for ad, (k, t) in KLIP.items():
        ffmpeg("-ss", str(t), "-i", f"{K}{k}.mp4", "-t", "6", "-an", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "17", f"{EK}s_{ad}.mp4")
    # LMC mozaiği üzerinde kendi kamera hareketimiz (gerçek görüntü)
    ffmpeg("-loop", "1", "-i", f"{EK}s_lmc_bulut.jpg", "-t", "6", "-vf",
           "scale=1188:-2,crop=1080:1920:(iw-1080)*t/6:(ih-1920)*t/6,fps=30,format=yuv420p", "-c:v", "libx264", "-crf", "17", f"{EK}s_lmc_pan.mp4")
    for ad, (k, t, kirp, bg) in BILESIK.items():
        genislik = 500 if ad == "lmc_acilis" else 720 if k == "lmc" else 1040
        ust = 668 if ad == "lmc_acilis" else 410 if k == "lmc" else 640
        ffmpeg("-loop", "1", "-i", f"{EK}s_{bg}.jpg", "-ss", str(t), "-i", f"{K}{k}.mp4", "-t", "6", "-an", "-filter_complex",
               f"[0:v]scale=-2:1920,crop=1080:1920,{'eq=brightness=0.05:gamma=1.15,' if ad == 'lmc_acilis' else ''}fps=30[b];[1:v]crop={kirp},scale={genislik}:-2,"
               f"{'setpts=0.5*PTS,' if ad == 'lmc_acilis' else ''}{'eq=brightness=0.05:gamma=1.35,' if k != 'lmc' else ''}pad=iw+12:ih+12:6:6:white,fps=30[a];"
               f"[b][a]overlay=(W-w)/2:{ust}:shortest=1,format=yuv420p[v]",
               "-map", "[v]", "-t", "6", "-c:v", "libx264", "-crf", "17", f"{EK}s_{ad}.mp4")


def kart(kicker, hero, title, foot):
    return {"kicker": kicker, "hero": hero, "title": title, "foot": foot}


# Short -> sahne -> [(görsel, süre payı sn ya da None=kalan, kart)]
ADIM = {
    1: {1: [("gc_a", 2.4), ("mw_mavi", None)], 2: [("car_a", None)], 4: [("mw_cekirdek", 4.0), ("ori_b", None)],
        5: [("mw_toz", None)], 6: [("rogue_a", None)], 7: [("mw_bati", None)], 8: [("ori_a", 3.75), ("bh_a", None)],
        9: [("gc_b", None)]},
    2: {1061: [("ori_b", 2.7), ("car_mavi", 3.0), ("car_c", None)], 62: [("bh_a", 3.5), ("mw_yildiz", None)],
        63: [("rogue_a", 3.7), ("car_kizil", 3.6),
             ("ori_merkez", None, kart("NASA FORECAST", "1,000+", "planets from microlensing", "Source: NASA exoplanets page"))],
        64: [("rogue_b", None)], 66: [("car_bati", 3.25), ("car_a", None)],
        67: [("lmc_sol", 3.3), ("ori_bati", None, kart("ONE STUDY: COULD FIND", "400", "Earth-mass rogue planets", "Source: NASA rogue planets page"))]},
    3: {1015: [("car_b", 2.6), ("ori_dogu", 2.9), ("car_a", None)],
        16: [("car_sutun", 4.0, kart("MIRROR WIDTH", "2.4 m", "Roman: the same as Hubble", "Source: NASA, Roman and Hubble")), ("car_c", None)],
        17: [("ori_merkez", 3.5), ("car_mavi", 3.5, kart("SAME SHARPNESS", "100×", "at least: Roman's field vs Hubble's", "Source: NASA, Roman and Hubble")), ("ori_a", None)],
        18: [("ori_ust", 3.0), ("car_bati", 3.0, kart("HUBBLE, ONE EXAMPLE", "432", "separate pointings", "Source: NASA, Roman and Hubble")), ("lmc_bar", None)],
        19: [("ori_bati", None, kart("ROMAN, SAME AREA", "2", "pointings, roughly", "Source: NASA, Roman and Hubble"))]},
    4: {1026: [("lmc_acilis", 2.7), ("lmc_bar", 2.9), ("lmc_pan", None)],
        27: [("lmc_bulut", None, kart("ROMAN'S VIEW", "10M+", "more than ten million stars", "Source: NASA"))],
        28: [("lmc_orta", None)], 29: [("lmc_a", 4.0), ("lmc_sol", None)], 30: [("lmc_c", None)], 31: [("lmc_bulut", None)]},
}

# görsel türü adımın rolüne göre: hareketli tur klibi = renkli ara, durağan mozaik = gerçek veri, kart = sayı/ölçek,
# LMC veri animasyonu = kanıt, CI Lab animasyonu = mekanizma çizimi; açılış klibi = çapa
def tur_bul(ad, k, sira):
    if sira == 0:
        return "capa"
    if k:
        return "olcek" if k["kicker"].startswith(("MIRROR", "SAME")) else "sayi"
    if ad in BILESIK:
        return "kanit_karti" if BILESIK[ad][0] == "lmc" else "diyagram"
    return "renkli_ara" if ad in KLIP or ad == "lmc_pan" else "gercek_veri"


def bilgi(ad):
    """(dosya, tür, kaynak, kredi, ekran etiketi, kaynak_turu, görsel olay)"""
    if ad in BILESIK:
        k = BILESIK[ad][0]
        if k == "lmc":
            return (f"ek/s_{ad}.mp4", "gercek_veri", "NASA Roman LMC veri animasyonu (bizim yerleşim)", LMC_KREDI,
                    "ILLUSTRATION (OUR LAYOUT OF NASA DATA)", "animasyon", ["veri animasyonu oynuyor"])
        return (f"ek/s_{ad}.mp4", "misyon", "NASA CI Lab artist animation SVS 20315 (bizim yerleşim)", LAB,
                "ILLUSTRATION (ARTIST ANIMATION)", "animasyon", ["animasyon oynuyor"])
    if ad == "lmc_pan":
        return (f"ek/s_{ad}.mp4", "gercek_veri", "Roman first-look mosaic (lmc), bizim kamera hareketi", STD, "", "", ["gerçek görüntüde kamera hareketi"])
    if ad in KLIP:
        return (f"ek/s_{ad}.mp4", "gercek_veri", "NASA Goddard Roman tour video", TUR_KREDI, "", "", ["gerçek görüntüde kamera hareketi"])
    return (f"ek/s_{ad}.jpg", "gercek_veri", f"Roman first-look mosaic ({FOTO[ad][0]})", STD, "", "", ["yavaş push-in"])


def main():
    foto_yap()
    klip_yap()
    p = D + "/shorts_plani.json"
    plan = json.load(open(p, encoding="utf-8"))
    for sh in plan["shorts"]:
        n = sh["n"]
        props = json.load(open(f"{ROOT}/projects/{KOD}/render_props_short{n}.json", encoding="utf-8"))
        sure = {int(s["id"]): s["duration_s"] for s in props["scenes"]}
        vb, gp = [], []
        for sid, adimlar in ADIM[n].items():
            beats, t = [], 0.0
            for a in adimlar:
                ad, d, k = a[0], a[1], a[2] if len(a) > 2 else None
                t1 = round(sure[sid] if d is None else t + d, 3)
                dosya, tur, kaynak, kredi, etiket, kt, olay = bilgi(ad)
                ikinci = len(gp) == 1
                tur = tur_bul(ad, k, len(gp))
                if ikinci:
                    ekran = "REAL ROMAN IMAGE"
                elif k:
                    ekran = "ILLUSTRATION (OUR CARD)"
                else:
                    ekran = etiket
                b = {"t0": round(t, 3), "t1": t1, "asset": dosya, "credit": kredi, "focus_x": 0.5}
                if ekran:
                    b["label"] = ekran
                if ad in BILESIK and not ikinci:
                    b["label_top"] = 540 if ad == "lmc_acilis" else 285 if BILESIK[ad][0] == "lmc" else 535
                if k:
                    b["card"] = k
                beats.append(b)
                gp.append({"id": len(gp) + 1, "scene": sid, "t0": b["t0"], "t1": t1, "duration_s": round(t1 - t, 3), "tur": tur,
                           "kaynak": kaynak, "lisans": "NASA kamu malı", "etiket": "REAL PHOTO" if ikinci else (ekran or ("REAL ROMAN FOOTAGE" if tur == "capa" else "")),
                           "ekran_etiketi": ekran, "kaynak_turu": kt, "gorsel_olay": olay + (["kart"] if k else []),
                           "asset": dosya, "credit": kredi})
                t = t1
            vb.append({"scene": sid, "beats": beats})
        sh["visual_beats"], sh["gorsel_plan"] = vb, gp
        sh.pop("experiment", None)
        if n == 1:  # DENEME SÜRÜMÜ: ilerleme çubuğu, büyük rakamla açılış, kelime vurgulu altyazı
            sh["hook"] = {"text": "300M+", "sub": "STARS, ONE IMAGE", "size": 250}
            sh["experiment"] = {"hook_seconds": 1.5, "caption_y": 1150, "credit_bottom_y": 1315,
                                "steps": [{"scene": 1, "label": "Step 1 · Look"}, {"scene": 5, "label": "Step 2 · Hidden"},
                                          {"scene": 8, "label": "Step 3 · Film"}, {"scene": 9, "label": "Step 4 · Ask"}],
                                "keywords": ["million", "stars", "focus", "monster", "black", "hole", "holes", "unseen", "strangest",
                                             "planets", "star", "movie", "hiding"]}
    ek_kredi = {1: "Animation: NASA's Goddard Space Flight Center/CI Lab. Tour footage producer: Scott Wiessinger (NASA Goddard).",
                2: "Animation: NASA's Goddard Space Flight Center/CI Lab. Tour footage producer: Scott Wiessinger (NASA Goddard).",
                3: "Tour footage producer: Scott Wiessinger (NASA Goddard).",
                4: "Image processing (blinking-star animation): Alyssa Pagan (STScI), Joseph DePasquale (STScI), Robert Hurt (Caltech/IPAC), Dario Fadda (STScI), Maxime Rizzo (NASA Goddard)."}
    for sh in plan["shorts"]:
        govde = sh["description"].split("\nCredits:")[0].split("\nImage colors")[0]
        ek = "" if sh["n"] == 4 else " Tour footage producer: Scott Wiessinger (NASA Goddard)."
        sh["description"] = govde + "\nImage colors are assigned to filters." + ek
    for sh in plan["shorts"]:
        if sh["n"] == 2:
            sh["hook"] = {"text": "GRAVITY REVEALS A PLANET", "sub": "NO STAR"}  # toplam en çok 6 kelime
    with open(p, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    print("GÖRSEL ADIMLAR:", {s["n"]: len(s["gorsel_plan"]) for s in plan["shorts"]})


if __name__ == "__main__":
    main()
