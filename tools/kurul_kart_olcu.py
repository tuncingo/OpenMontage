#!/usr/bin/env python3
"""Rebel Minds: Cosmos — Shorts ekran kartlarının taşma ölçümü (remotion-composer/src/RebelShort.tsx `BeatCard` ile aynı sabitler).

Kural: metin genişliği (+ harf aralığı) <= kart iç genişliği (kart genişliği - dolgu - kenar çizgisi) ve kart <= ekran - güvenli kenar.
Kartın büyük sayısı (`hero`) tek satırdır: boyut metne göre küçültülür (`hero_boyutu`); en küçük boyutta da sığmıyorsa hata.
Başlık/satır/not metni sarılabilir ama tek bir kelime iç genişliğe sığmalıdır.
Ölçüm Inter woff2 dosyalarından (fontTools); fontTools yoksa güvenli (geniş) bir ortalama kullanılır.
"""
from __future__ import annotations

import os

W = 1080
SAFE_L, SAFE_W = 60, 840          # kart: x 60..900 (sağda 180 px uygulama arayüzü payı)
RIGHT_UI = 180
PAD_X, BORDER = 30, 8             # BeatCard: padding 22/30/24/30 + 8 px sol çizgi
INNER = SAFE_W - 2 * PAD_X - BORDER
HERO_MAX, HERO_MIN, HERO_WEIGHT, HERO_LS = 200, 90, 300, -3
FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "remotion-composer", "src", "fonts")
_CACHE: dict = {}


def _font(weight):
    if weight in _CACHE:
        return _CACHE[weight]
    f = None
    try:
        from fontTools.ttLib import TTFont
        name = {300: "Inter-300-latin.woff2", 400: "Inter-400-latin.woff2", 500: "Inter-500-latin.woff2", 600: "Inter-SemiBold-latin.woff2"}[weight]
        t = TTFont(os.path.join(FONTS, name))
        f = (t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm)
    except Exception:
        f = None
    _CACHE[weight] = f
    return f


def genislik(text, weight, size, letter_spacing=0.0):
    """Tek satır metin genişliği (px)."""
    f = _font(weight)
    n = len(text)
    if not f:
        return n * size * 0.78 + n * letter_spacing  # fontTools yok: büyük harf için geniş tahmin
    cmap, hmtx, upm = f
    adv = sum(hmtx[cmap.get(ord(c), "space")][0] if cmap.get(ord(c)) else upm * 0.6 for c in text)
    return adv / upm * size + n * letter_spacing


def hero_boyutu(text):
    """TSX ile aynı: iç genişliğe sığan en büyük boyut (<= HERO_MAX)."""
    w200 = genislik(text, HERO_WEIGHT, 200, HERO_LS)
    return min(HERO_MAX, int(200 * INNER * 0.97 / w200)) if w200 > 0 else HERO_MAX


def kart_kontrol(card):
    """[(hata metni)]: taşma yoksa boş liste."""
    h = []
    if SAFE_L + SAFE_W > W - RIGHT_UI:
        h.append("kart ekran güvenli alanının dışında")
    hero = card.get("hero")
    if hero:
        s = hero_boyutu(hero)
        if s < HERO_MIN:
            h.append(f"büyük yazı '{hero}' en küçük boyutta ({HERO_MIN}px) bile sığmıyor")
        elif genislik(hero, HERO_WEIGHT, s, HERO_LS) > INNER:
            h.append(f"büyük yazı '{hero}' {s}px'te {genislik(hero, HERO_WEIGHT, s, HERO_LS):.0f} > {INNER} px")
    parcalar = [(card.get("kicker"), 600, 30, 6), (card.get("title"), 600, 44 if hero else 52, 0), (card.get("foot"), 400, 28, 0)]
    parcalar += [(l, 500, 38, 2) for l in card.get("lines") or []]
    for metin, w, size, ls in parcalar:
        for kelime in str(metin or "").split():
            if genislik(kelime, w, size, ls) > INNER:
                h.append(f"'{kelime}' ({size}px) iç genişliği ({INNER} px) aşıyor")
    return h
