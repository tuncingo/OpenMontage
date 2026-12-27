#!/usr/bin/env python3
"""Rebel Minds: Cosmos — görsel plan denetimi (kanal/ogrenilenler.md bölüm E).

`/gorsel-kurul` onaydan ÖNCE bu denetimi çalıştırır:  python3 tools/kurul.py gorsel-denetim <kod>
Girdi : bolumler/<kod>/sahne_plani.json  (+ varsa production.json: kaynak/kredi boşsa oradan doldurulur) + gercek_arama.md
Çıktı : bolumler/<kod>/gorsel_plan_tablosu.md  (sahne, tür, kaynak, lisans, etiket) ve kurul_raporu.md içine "Görsel plan denetimi (E)" bölümü.
Eksik varsa çıkış kodu 1 (onay verilmez); eski planlarda (hiçbir sahnede `tur` yok) denetim ATLANIR.

Sahne alanları (Yönetmen yazar; hepsi isteğe bağlı eski planlar için):
  uc_boyut   true → kendi 3B sahnemiz (AI sayılmaz; hareketli sayılır; etiket "3D VISUALIZATION (based on NASA data)" ya da ILLUSTRATION)
  tur        capa | misyon | gercek_veri | dunya_benzetmesi | diyagram | kanit_karti | olcek | sayi | metafor | renkli_ara
  kaynak     örn. "NASA Goddard CIL", "NASA SVS 14095", "kendi diyagramımız"
  lisans     "NASA kamu malı" | "koşullu: ESA ..." | "stok: Pexels (CC0 benzeri)" | "kendi"
  lisans_kaniti  koşullu / stok öğe için lisans kanıtı (URL ya da kayıt) — koşullu öğede zorunlu
  etiket     "REAL PHOTO" | "ILLUSTRATION (...)" | "AI ILLUSTRATION"  (CGI/animasyon/yapay görselde zorunlu)
  ai_gorsel  true  → yapay görsel (gercek_arama.md, bilimsel_dogruluk, "AI ILLUSTRATION" zorunlu; kanıt sahnesinde yasak)
  bilimsel_dogruluk  AI klip için tek satır: araştırma notlarındaki gerçeklerle uyum (ışık rengi, sis, sıcaklık, atmosfer ...)
  mekanizma  aynı süreci anlatan sahnelerin ortak grup adı (hepsi tek bir diyagramın adımları: tur=diyagram, diyagram_adim 1..n)
  gorsel_olay  sahnedeki görsel olaylar (kesme, zoom, bindirme, diyagram adımı, sayaç); 8 sn'den uzun sahnede yazılmalı
"""
from __future__ import annotations

import json
import os
import re

TURLER = ("capa", "misyon", "gercek_veri", "dunya_benzetmesi", "diyagram", "kanit_karti", "olcek", "sayi", "metafor", "renkli_ara")
ETIKET_ZORUNLU = ("capa", "misyon", "diyagram", "metafor", "sayi", "olcek")  # çizim/animasyon/CGI türleri
KOSULLU_IPUCLARI = ("koşullu", "kosullu", "stok", "esa", "jaxa", "rocket lab", "wikimedia", "pexels", "pixabay")
KANIT_SAHNESI = ("kanit_karti", "gercek_veri")


def _sure(s) -> float:
    try:
        return float(s.get("duration_s") or 0)
    except (TypeError, ValueError):
        return 0.0


def _ai_mi(s) -> bool:
    return bool(s.get("ai_gorsel")) or "ai illustration" in str(s.get("etiket", "")).lower()


def _kosullu_mu(s) -> bool:
    return any(k in str(s.get("lisans", "")).lower() for k in KOSULLU_IPUCLARI) and "kamu malı" not in str(s.get("lisans", "")).lower()


def _uc_boyut(s) -> bool:
    return bool(s.get("uc_boyut")) or "3d visualization" in str(s.get("etiket", "")).lower()


def _hareketli(s) -> bool:
    """Bölüm F-c: gerçek video, NASA animasyonu ya da kendi 3B sahnemiz. Fotoğraf + kaydırma, kart ve çizim sabittir."""
    if _ai_mi(s):
        return False
    if _uc_boyut(s) or str(s.get("asset", "")).lower().endswith((".mp4", ".webm", ".mov")):
        return True
    return str(s.get("media", "")).lower() == "video"


def hareket(adimlar, uzun: bool, ayar: dict) -> tuple[str, list[str]]:
    """(özet satırı, uyarılar). `adimlar`: sıralı sahne/görsel adımı listesi. Yalnızca UYARI üretir, engellemez."""
    toplam = sum(_sure(s) for s in adimlar)
    if not toplam:
        return "", []
    har = sum(_sure(s) for s in adimlar if _hareketli(s))
    uc = sum(_sure(s) for s in adimlar if _uc_boyut(s))
    ozet = f"hareketli {har:.0f} sn / sabit {toplam - har:.0f} sn (%{100 * har / toplam:.0f} hareketli; kendi 3B {uc:.0f} sn)"
    uy = []
    pay = float(ayar.get("method_motion_min_share", 0.45))
    if uzun and har / toplam < pay:
        uy.append(f"hareket payı %{100 * har / toplam:.0f} < %{100 * pay:.0f} (F-c)")
    esik = float(ayar.get("method_motion_opening_long_s", 30) if uzun else ayar.get("method_motion_opening_short_s", 3))
    t = 0.0
    for s in adimlar:
        if t < esik and not _hareketli(s):
            uy.append(f"ilk {esik:g} sn yalnızca hareketli olmalı; {t:.1f}. saniyede sabit görüntü (sahne {s.get('scene', s.get('id'))}) (F-c)")
            break
        t += _sure(s)
    for s in adimlar:
        if _hareketli(s) and _sure(s) > float(ayar.get("method_clip_max_s", 8)):
            uy.append(f"sahne {s.get('scene', s.get('id'))}: klip {_sure(s):g} sn > {ayar.get('method_clip_max_s', 8):g} sn (F-c)")
    return ozet, uy


def denetle(plan: dict, ayar: dict, gercek_arama: str | None, uretim: dict | None = None):
    """(satirlar, hatalar, uyarilar, atlandi). `satirlar`: tablo satırları (dict)."""
    sahneler = plan.get("scenes", [])
    if not any(s.get("tur") for s in sahneler):
        return [], [], [], True
    uret = {int(x["id"]): x for x in (uretim or {}).get("scenes", [])}
    hatalar, uyarilar, satirlar = [], [], []
    toplam = sum(_sure(s) for s in sahneler) or 1.0
    uzun = toplam > float(ayar.get("long_video_min_s", 120))

    for s in sahneler:
        sid = int(s["id"])
        u = uret.get(sid, {})
        kaynak = s.get("kaynak") or ""
        if not kaynak:
            for k in ("video", "image"):
                g = u.get(k)
                if isinstance(g, dict) and g.get("nasa_id"):
                    kaynak = f"{g.get('source', '')} {g['nasa_id']}".strip()
                    break
        satirlar.append({"id": sid, "sure": _sure(s), "tur": s.get("tur", ""), "kaynak": kaynak, "lisans": s.get("lisans", ""),
                         "etiket": s.get("etiket", ""), "ai": _ai_mi(s)})

        if not s.get("tur"):
            hatalar.append(f"sahne {sid}: tür atanmamış")
        elif s["tur"] not in TURLER:
            hatalar.append(f"sahne {sid}: bilinmeyen tür \"{s['tur']}\" (geçerli: {', '.join(TURLER)})")
        if not str(s.get("lisans", "")).strip():
            hatalar.append(f"sahne {sid}: lisans alanı boş")
        elif _kosullu_mu(s) and not str(s.get("lisans_kaniti", "")).strip():
            hatalar.append(f"sahne {sid}: koşullu/stok lisans (\"{s['lisans']}\") için lisans_kaniti yok; açıklamaya atıf yazılmadan yayınlanmaz (E-i)")
        if s.get("tur") in ETIKET_ZORUNLU and not str(s.get("etiket", "")).strip():
            hatalar.append(f"sahne {sid}: {s['tur']} sahnesinde etiket yok (ILLUSTRATION (...) / REAL PHOTO / AI ILLUSTRATION; E-k)")
        if s.get("tur") not in ("diyagram", "kanit_karti", "sayi") and not str(kaynak).strip():
            hatalar.append(f"sahne {sid}: kaynak satırı yok (E-k)")
        if _sure(s) > float(ayar.get("method_event_max_gap_s", 8)) and not s.get("gorsel_olay"):
            uyarilar.append(f"sahne {sid}: {_sure(s):g} sn ama gorsel_olay yok (en az her {ayar.get('method_event_max_gap_s', 8):g} sn'de bir görsel olay; E-b)")

        if _ai_mi(s):
            if "ai illustration" not in str(s.get("etiket", "")).lower():
                hatalar.append(f"sahne {sid}: AI görselde \"AI ILLUSTRATION\" etiketi yok (E-j)")
            if not str(s.get("bilimsel_dogruluk", "")).strip():
                hatalar.append(f"sahne {sid}: AI görsel için bilimsel_dogruluk satırı yok (E-j)")
            if s.get("tur") in KANIT_SAHNESI or s.get("purpose") == "evidence" or s.get("evidence_update"):
                hatalar.append(f"sahne {sid}: AI görsel kanıt anında KULLANILAMAZ (E-j)")
            if not gercek_arama:
                hatalar.append(f"sahne {sid}: AI görsel var ama gercek_arama.md yok (E-j: önce gerçek NASA/ESA malzemesi aranır)")
            elif not re.search(rf"(?<!\d){sid}(?!\d)", gercek_arama):
                hatalar.append(f"sahne {sid}: gercek_arama.md bu sahne için denenen sorguları/gerekçeyi içermiyor (E-j)")

    # art arda aynı tür
    for a, b in zip(sahneler, sahneler[1:]):
        if a.get("tur") and a.get("tur") == b.get("tur"):
            hatalar.append(f"sahne {a['id']} ve {b['id']}: art arda aynı tür ({a['tur']}) (E-b)")

    # çapa
    capalar = [s for s in sahneler if s.get("tur") == "capa"]
    if uzun:
        mn, mx = int(ayar.get("method_anchor_min", 3)), int(ayar.get("method_anchor_max", 5))
        if len(capalar) > mx:
            hatalar.append(f"{len(capalar)} çapa sahnesi var; uzun videoda en çok {mx} (E-a: 25 kez tekrar etme)")
        elif len(capalar) < mn:
            uyarilar.append(f"{len(capalar)} çapa sahnesi var; uzun videoda {mn}-{mx} olmalı (konunun kamu malı bir \"oradaymışsın\" görüntüsü varsa; E-a)")
        a0, a1 = float(ayar.get("method_anchor_min_s", 4)), float(ayar.get("method_anchor_max_s", 6))
        for s in capalar:
            if not a0 <= _sure(s) <= a1:
                uyarilar.append(f"sahne {s['id']}: çapa {_sure(s):g} sn; {a0:g}-{a1:g} sn olmalı (E-a)")
    # mekanizma = tek diyagramın adım adım inşası
    gruplar: dict = {}
    for s in sahneler:
        if s.get("mekanizma"):
            gruplar.setdefault(s["mekanizma"], []).append(s)
    for ad, g in gruplar.items():
        if any(s.get("tur") != "diyagram" for s in g):
            hatalar.append(f"mekanizma \"{ad}\": sahneler {[s['id'] for s in g]} hepsi tur=diyagram olmalı; süreci anlatırken başka görüntüye kaçma (E-c)")
        adimlar = [s.get("diyagram_adim") for s in g]
        if adimlar != list(range(1, len(g) + 1)):
            hatalar.append(f"mekanizma \"{ad}\": diyagram_adim 1..{len(g)} sırasıyla verilmeli (progressive build), bulunan: {adimlar} (E-c)")
    # AI payı
    ai_sure = sum(_sure(s) for s in sahneler if _ai_mi(s))
    if ai_sure / toplam > float(ayar.get("method_ai_max_share", 0.25)):
        uyarilar.append(f"AI görsel payı %{100 * ai_sure / toplam:.0f} > %{100 * float(ayar.get('method_ai_max_share', 0.25)):.0f} (E-j; deneyerek ayarlanır)")
    ozet, hu = hareket(sahneler, uzun, ayar)
    if ozet:
        uyarilar += [f"HAREKET: {ozet}"] + hu
    return satirlar, hatalar, uyarilar, False


def tablo_md(kod: str, satirlar, hatalar, uyarilar) -> str:
    md = [f"# Görsel plan tablosu — {kod}", "", "Bölüm E denetimi (kanal/ogrenilenler.md). Onaydan ÖNCE.", "",
          "| Sahne | Süre | Tür | Kaynak | Lisans | Etiket |", "|---|---|---|---|---|---|"]
    for r in satirlar:
        md.append(f"| {r['id']} | {r['sure']:g} | {r['tur']} | {r['kaynak']} | {r['lisans']} | {r['etiket'] or ''}{' (AI)' if r['ai'] and 'AI' not in str(r['etiket']) else ''} |")
    md += ["", f"**Sonuç:** {'ONAY VERİLMEZ — eksikler var' if hatalar else 'onaylanabilir'}", ""]
    md += [f"- ❌ {h}" for h in hatalar] + [f"- ⚠️ {u}" for u in uyarilar]
    return "\n".join(md) + "\n"


def rapor_bolumu(hatalar, uyarilar, atlandi: bool) -> str:
    b = ["## Görsel plan denetimi (E)", ""]
    if atlandi:
        b.append("Atlandı: planda `tur` alanı yok (bölüm E öncesi plan).")
    elif hatalar:
        b.append("**ONAY VERİLMEZ.** Eksikler:")
        b += [f"- ❌ {h}" for h in hatalar]
    else:
        b.append("Eksik yok; plan onaylanabilir.")
    if uyarilar and not atlandi:
        b += ["", "Uyarılar:"] + [f"- ⚠️ {u}" for u in uyarilar]
    return "\n".join(b) + "\n"


def rapora_yaz(yol: str, bolum: str) -> None:
    """kurul_raporu.md içindeki \"## Görsel plan denetimi (E)\" bölümünü değiştirir ya da sona ekler."""
    metin = open(yol, encoding="utf-8").read() if os.path.exists(yol) else "# Kurul raporu\n\n"
    metin = re.sub(r"\n## Görsel plan denetimi \(E\)\n.*?(?=\n## |\Z)", "\n", metin, flags=re.S)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin.rstrip("\n") + "\n\n" + bolum)


ZORUNLU_ILK_KOD = "2026-12-12"  # episodes with this code or later must carry `tur` fields (rule E)


def tur_zorunlu(kod: str) -> bool:
    """True when the episode code starts with a date >= 2026-12-12 (older episodes may lack `tur`)."""
    return bool(re.match(r"\d{4}-\d{2}-\d{2}", kod or "")) and kod[:10] >= ZORUNLU_ILK_KOD


def calistir(klasor: str, kod: str, ayar: dict) -> int:
    plan = json.load(open(os.path.join(klasor, "sahne_plani.json"), encoding="utf-8"))
    ga = os.path.join(klasor, "gercek_arama.md")
    gercek = open(ga, encoding="utf-8").read() if os.path.exists(ga) else None
    pp = os.path.join(klasor, "production.json")
    uretim = json.load(open(pp, encoding="utf-8")) if os.path.exists(pp) else None
    satirlar, hatalar, uyarilar, atlandi = denetle(plan, ayar, gercek, uretim)
    if atlandi and tur_zorunlu(kod):
        msg = f"planda `tur` alanı yok; {ZORUNLU_ILK_KOD} ve sonrası bölümlerde zorunlu (bölüm E)"
        print("EKSİK:", msg)
        rapora_yaz(os.path.join(klasor, "kurul_raporu.md"), rapor_bolumu([msg], [], False))
        return 1
    if atlandi:
        print("ATLANDI: planda `tur` alanı yok (bölüm E öncesi plan); Yönetmen yeni planlarda her sahneye tür atar")
        rapora_yaz(os.path.join(klasor, "kurul_raporu.md"), rapor_bolumu([], [], True))
        return 0
    with open(os.path.join(klasor, "gorsel_plan_tablosu.md"), "w", encoding="utf-8") as f:
        f.write(tablo_md(kod, satirlar, hatalar, uyarilar))
    rapora_yaz(os.path.join(klasor, "kurul_raporu.md"), rapor_bolumu(hatalar, uyarilar, False))
    for h in hatalar:
        print("EKSİK:", h)
    for u in uyarilar:
        print("UYARI:", u)
    print(f"GÖRSEL PLAN: {len(satirlar)} sahne — {'ONAY VERİLMEZ' if hatalar else 'onaylanabilir'} → bolumler/{kod}/gorsel_plan_tablosu.md")
    return 1 if hatalar else 0


# ------------------------------------------------------------------ Shorts planı (bölüm E + C-h + kanca formülü)
UZUN_VIDEO_LINK = "youtube.com/watch?v="


def denetle_shorts(sp: dict, ayar: dict, kod: str = ""):
    """shorts_plani.json -> (tablolar, hatalar, uyarilar). Her Short'un `gorsel_plan` adımları bölüm E denetiminden geçer;
    ek olarak: adım süreleri (C-h: 3-5 sn; yalnızca anlatısı <= 3 sn olan sahnelerde tek görsel >= 2.5 sn; açılışın ilk iki adımı 2-3 sn), ilk adım gerçek hareketli klip, 3 sn içinde REAL PHOTO,
    kanca <= 6 kelime, açıklama + sabit yorumda uzun video bağlantısı, AI görsel yok."""
    hatalar, uyarilar, tablolar = [], [], {}
    for sh in sp.get("shorts", []):
        n = sh.get("n")
        gp = sh.get("gorsel_plan") or []
        if not gp:
            hatalar.append(f"Short {n}: gorsel_plan yok")
            continue
        plan = {"scenes": [{**g, "id": g["id"], "duration_s": g["duration_s"]} for g in gp]}
        satirlar, h, u, atlandi = denetle(plan, ayar, None)
        hatalar += [f"Short {n}: {x}" for x in h]
        uyarilar += [f"Short {n}: {x}" for x in u]
        tablolar[n] = satirlar
        mx = float(ayar.get("short_beat_max_s", 5.5))
        for i, g in enumerate(gp):
            d = float(g["duration_s"])
            # C-h: a visual changes every 3-5 s. Exceptions, each written in kanal/ogrenilenler.md C-h:
            #  - first beat (the moving hook clip): 2.0-3.0 s; second beat (the REAL PHOTO after the hook): 2.5-3.0 s
            #  - a scene whose narration is <= 3.0 s long keeps ONE picture of >= 2.5 s (`sahne_anlati_s` in the plan)
            #  - every other beat: >= 3.0 s
            anl = g.get("sahne_anlati_s")
            if i == 0:
                mn = 2.0
            elif i == 1:
                mn = 2.5
                if d > 3.0 + 1e-9:
                    hatalar.append(f"Short {n}: adım {g['id']} {d:g} sn; kancadan sonraki gerçek fotoğraf 2.5-3 sn olmalı")
            elif anl is not None and float(anl) <= 3.0:
                mn = 2.5
            else:
                mn = 3.0
            if d > mx + 0.05:  # 0.05 s: rounding of the narration length (e.g. 5.51 s)
                hatalar.append(f"Short {n}: adım {g['id']} {d:g} sn > {mx:g} sn (C-h: görsel 3-5 sn'de değişir)")
            elif d < mn:
                hatalar.append(f"Short {n}: adım {g['id']} {d:g} sn < {mn:g} sn")
            if g.get("ai_gorsel"):
                hatalar.append(f"Short {n}: adım {g['id']} AI görsel; bu plan yapay görsel içermez")
        # (a) every CGI / model / animation / illustration picture carries an on-screen label (`ekran_etiketi`, a visible pill from frame 0)
        for g in gp:
            metin = (str(g.get("kaynak_turu", "")) + " " + str(g.get("etiket", "")) + " " + str(g.get("kaynak", ""))).lower()
            if g.get("kaynak_turu") in ("model", "cgi", "animasyon", "illustrasyon") or any(k in metin for k in ("model of", "simulated", "artist concept", "artist's concept", "cgi", "animation")) \
                    or str(g.get("etiket", "")).startswith("ILLUSTRATION") and not str(g.get("etiket", "")).startswith("ILLUSTRATION (our"):
                if not str(g.get("ekran_etiketi", "")).strip():
                    hatalar.append(f"Short {n}: adım {g['id']} model/CGI/illüstrasyon ({g.get('asset')}) ama ekran etiketi (ekran_etiketi) boş (zorunlu)")
                elif "ILLUSTRATION" not in str(g["ekran_etiketi"]).upper() and "REAL FOOTAGE" not in str(g["ekran_etiketi"]).upper():
                    hatalar.append(f"Short {n}: adım {g['id']} ekran etiketi 'ILLUSTRATION (...)' biçiminde olmalı")
        # (b) card text must not overflow its box (tools/kurul_kart_olcu.py)
        import sys as _sys
        _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import kurul_kart_olcu
        for vb in sh.get("visual_beats") or []:
            for b in vb.get("beats", []):
                for x in kurul_kart_olcu.kart_kontrol(b["card"]) if b.get("card") else []:
                    hatalar.append(f"Short {n}: sahne {vb['scene']} kart taşması: {x}")
        # (c) from episode code 2026-12-12 on, tile photos carry a short readable REAL PHOTO tag
        if tur_zorunlu(kod) and not sh.get("real_photo_label"):
            hatalar.append(f"Short {n}: real_photo_label açık değil (2026-12-12 ve sonrası: karo fotoğraflarında okunabilir 'REAL PHOTO' etiketi)")
        ilk, ikinci = gp[0], gp[1] if len(gp) > 1 else {}
        if ilk.get("tur") not in ("capa", "misyon", "gercek_veri") or not str(ilk.get("asset", "")).lower().endswith(".mp4"):
            hatalar.append(f"Short {n}: ilk adım hareketli gerçek klip (.mp4, tür capa/misyon/gercek_veri) olmalı (kanca formülü)")
        if float(ilk["duration_s"]) > 3.0:
            hatalar.append(f"Short {n}: ilk adım {ilk['duration_s']:g} sn; ikinci adım 3 sn içinde başlamalı")
        if ikinci.get("tur") != "gercek_veri" or "REAL PHOTO" not in str(ikinci.get("etiket", "")):
            hatalar.append(f"Short {n}: ikinci adım 'REAL PHOTO' etiketli gerçek fotoğraf olmalı (kanca formülü: ~2-3 sn içinde karo fotoğrafı)")
        hook = (sh.get("hook") or {}).get("text", "")
        if len(hook.split()) > 6:
            hatalar.append(f"Short {n}: kanca yazısı {len(hook.split())} kelime (en çok 6)")
        if len(str(sh.get("first_sentence", "")).split()) > 10:
            uyarilar.append(f"Short {n}: ilk cümle {len(sh['first_sentence'].split())} kelime (kural: 8-10)")
        for alan in ("description", "pinned_comment"):
            if UZUN_VIDEO_LINK not in str(sh.get(alan, "")):
                hatalar.append(f"Short {n}: {alan} içinde uzun video bağlantısı yok")
        if not sh.get("loop_closing"):
            uyarilar.append(f"Short {n}: kapanış/döngü notu yok (kanal/shorts_kurallari.md kural 6)")
    return tablolar, hatalar, uyarilar


def shorts_tablo_md(kod: str, sp: dict, tablolar, hatalar, uyarilar) -> str:
    md = [f"# Shorts görsel planı — {kod}", "", "Bölüm E denetimi + C-h + kanca formülü. Render yok.", ""]
    for sh in sp.get("shorts", []):
        n = sh["n"]
        md += [f"## Short {n} — {sh['title']}", "",
               f"- Sahneler: {sh['scenes']} · tahmini süre: {sh.get('estimated_s')} sn",
               f"- İlk cümle: \"{sh.get('first_sentence')}\"", f"- Kanca yazısı: **{sh['hook']['text']}** ({sh['hook'].get('sub', '')})",
               f"- İlk 2 sn: {sh.get('hook_first_2s')}", f"- En güçlü iddia: {sh.get('strongest_claim')}", f"- Kapanış/döngü: {sh.get('loop_closing')}", "",
               "| # | Sahne | Zaman | Tür | Kaynak | Lisans | Etiket |", "|---|---|---|---|---|---|---|"]
        for g in sh.get("gorsel_plan", []):
            md.append(f"| {g['id']} | {g['scene']} | {g['t0']:g}-{g['t1']:g} | {g['tur']} | {g['kaynak']} | {g['lisans']} | {g['etiket']} |")
        md.append("")
    md += [f"**Sonuç:** {'ONAY VERİLMEZ — eksikler var' if hatalar else 'onaylanabilir'}", ""]
    md += [f"- ❌ {h}" for h in hatalar] + [f"- ⚠️ {u}" for u in uyarilar]
    return "\n".join(md) + "\n"


def calistir_shorts(klasor: str, kod: str, ayar: dict) -> int:
    sp = json.load(open(os.path.join(klasor, "shorts_plani.json"), encoding="utf-8"))
    tablolar, hatalar, uyarilar = denetle_shorts(sp, ayar, kod)
    with open(os.path.join(klasor, "shorts_gorsel_plan_tablosu.md"), "w", encoding="utf-8") as f:
        f.write(shorts_tablo_md(kod, sp, tablolar, hatalar, uyarilar))
    b = ["## Shorts planı ve görsel denetimi (E)", ""]
    b += ["| Short | İlk cümle / başlık | İlk 2 sn kanca | Sahneler | En güçlü iddia | Kapanış/döngü | Süre |", "|---|---|---|---|---|---|---|"]
    for sh in sp.get("shorts", []):
        b.append(f"| {sh['n']} | {sh['first_sentence']} / {sh['title']} | {sh['hook']['text']} — {sh.get('hook_first_2s','')} | {sh['scenes']} | {sh.get('strongest_claim','')} | {sh.get('loop_closing','')} | ~{sh.get('estimated_s')} sn |")
    b += ["", "Sahne/adım tabloları: `shorts_gorsel_plan_tablosu.md`.", ""]
    b += (["**ONAY VERİLMEZ.** Eksikler:"] + [f"- ❌ {h}" for h in hatalar]) if hatalar else ["Eksik yok; Shorts planı onaylanabilir."]
    if uyarilar:
        b += ["", "Uyarılar:"] + [f"- ⚠️ {u}" for u in uyarilar]
    yol = os.path.join(klasor, "kurul_raporu.md")
    metin = open(yol, encoding="utf-8").read() if os.path.exists(yol) else "# Kurul raporu\n\n"
    metin = re.sub(r"\n## Shorts planı ve görsel denetimi \(E\)\n.*?(?=\n## |\Z)", "\n", metin, flags=re.S)
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin.rstrip("\n") + "\n\n" + "\n".join(b) + "\n")
    for h in hatalar:
        print("EKSİK:", h)
    for u in uyarilar:
        print("UYARI:", u)
    print(f"SHORTS GÖRSEL PLAN: {len(sp.get('shorts', []))} Short — {'ONAY VERİLMEZ' if hatalar else 'onaylanabilir'} → bolumler/{kod}/shorts_gorsel_plan_tablosu.md")
    return 1 if hatalar else 0
