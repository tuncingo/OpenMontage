#!/usr/bin/env python3
"""Bu bölümün kendi sayaç, kart ve diyagramlarını parlak zeminde animasyon klibi olarak assets/scene_XXX.mp4 yazar.
Önce `gorsel_hazirla.py assets` çalışmış olmalı (arka plan = seçilen Roman kırpımı).
Kullanım: python3 grafik_sahneleri.py [sahne,sahne] | ornek sahne,sahne (yalnız tek kare PNG)"""
import glob, json, math, os, subprocess, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
import gorsel_hazirla as G
D = os.path.dirname(os.path.abspath(__file__)); K = D + "/kaynak/"
W, H, FPS = 1920, 1080, 30
TEAL, AMBER, WHITE, INK = (98, 214, 230), (255, 184, 92), (246, 248, 255), (8, 16, 34)
PLAN = {int(s["id"]): s for s in json.load(open(D + "/sahne_plani.json"))["scenes"]}
_F = {}
KAYNAK11 = "Source: science.nasa.gov/mission/roman-space-telescope/rogue-planets/"  # script.md S11
KUTU = []  # yazı kutuları (kenar boşluğu ve sayaç çakışması denetimi)
# sayaç (sol üst, x 192-760, y 100-200) diyagram yazılarının üstüne binmesin: çizim katmanı küçültülüp aşağı alınır
KUCULT = {16: (.84, 154, 150), 35: (.84, 154, 150), 55: (.84, 154, 150), 60: (.84, 154, 150)}


def F(size, w="Medium"):
    if (size, w) not in _F:
        _F[(size, w)] = ImageFont.truetype(f"/usr/share/fonts/opentype/inter/InterDisplay-{w}.otf", size)
    return _F[(size, w)]


def p(t, a, d=0.6):
    x = min(1.0, max(0.0, (t - a) / d))
    return x * x * (3 - 2 * x)


class C:
    def __init__(self):
        self.pl = Image.new("RGBA", (W, H)); self.fg = Image.new("RGBA", (W, H))
        self.P = ImageDraw.Draw(self.pl); self.d = ImageDraw.Draw(self.fg)

    def panel(s, box, a=1.0, fill=INK, al=190):
        if a > 0:
            s.P.rounded_rectangle(box, 28, fill=fill + (int(al * a),))

    def ust(s, box, a=1.0):
        if a > 0:
            s.d.rounded_rectangle(box, 28, fill=INK + (int(250 * a),))

    def text(s, x, y, txt, size, fill=WHITE, a=1.0, w="Medium", anchor="mm"):
        if a > 0.5:
            x0, y0, x1, y1 = s.d.textbbox((x, y), txt, font=F(size, w), anchor=anchor, stroke_width=max(2, size // 30))
            KUTU.append((x0, y0, x1, y1, txt))
        if a > 0.01:
            al = int(255 * a)
            s.d.text((x, y), txt, font=F(size, w), fill=fill + (al,), anchor=anchor, stroke_width=max(2, size // 30), stroke_fill=INK + (al,))

    def line(s, pts, fill=TEAL, width=8, a=1.0, frac=1.0):
        if a <= 0.01 or frac <= 0:
            return
        seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; kalan = sum(seg) * min(1, frac); out = [pts[0]]
        for i, L in enumerate(seg):
            if kalan >= L:
                out.append(pts[i + 1]); kalan -= L
            else:
                if L:
                    (x0, y0), (x1, y1) = pts[i], pts[i + 1]; out.append((x0 + (x1 - x0) * kalan / L, y0 + (y1 - y0) * kalan / L))
                break
        if len(out) > 1:
            s.d.line(out, fill=INK + (int(200 * a),), width=width + 8, joint="curve")
            s.d.line(out, fill=fill + (int(255 * a),), width=width, joint="curve")

    def circle(s, x, y, r, fill=None, outline=None, width=8, a=1.0):
        if a > 0.01 and r > 0:
            s.d.ellipse((x - r, y - r, x + r, y + r), fill=fill + (int(255 * a),) if fill else None,
                        outline=outline + (int(255 * a),) if outline else None, width=width)

    def rect(s, box, outline=TEAL, width=8, a=1.0, fill=None, r=0):
        if a > 0.01:
            s.d.rounded_rectangle(box, r, outline=outline + (int(255 * a),), width=width, fill=fill + (int(255 * a),) if fill else None)

    def star(s, x, y, r, col=AMBER, a=1.0, rays=12):
        for i in range(rays):
            q = math.tau * i / rays
            s.line([(x + math.cos(q) * r * 1.15, y + math.sin(q) * r * 1.15), (x + math.cos(q) * r * 1.55, y + math.sin(q) * r * 1.55)], col, 7, a)
        s.circle(x, y, r, fill=col, a=a)

    def person(s, x, foot, h, col=WHITE, a=1.0):
        s.circle(x, foot - h * .9, h * .09, fill=col, a=a)
        for pts in ([(x, foot - h * .8), (x, foot - h * .42)], [(x, foot - h * .42), (x - h * .12, foot)], [(x, foot - h * .42), (x + h * .12, foot)],
                    [(x - h * .17, foot - h * .5), (x, foot - h * .75), (x + h * .17, foot - h * .5)]):
            s.line(pts, col, max(8, int(h * .045)), a)


def sig(n):
    return f"{int(n):,}"


# ---- arka planlar -----------------------------------------------------------------
def yukle(path):
    return ImageOps.fit(Image.open(path).convert("RGB"), (W, H), Image.LANCZOS)


def arka(sid):
    img = G.kirp_sahne(sid)
    if img is not None:
        return ImageOps.fit(img, (W, H), Image.LANCZOS)
    m = json.load(open(f"{D}/adaylar/scene_{sid:03d}/meta.json")); sec = 0
    for f in sorted(glob.glob(D + "/secimler/*.json")):
        for x in json.load(open(f))["selections"]:
            if x["scene_id"] == sid:
                sec = x["chosen"]
    c = [a for a in m["candidates"] if a["index"] == sec]
    return yukle((c or m["candidates"])[0]["full_url"])


def ikinci(sid):
    img = G.kirp_sahne(f"{sid}.2")
    if img is not None:
        return ImageOps.fit(img, (W, H), Image.LANCZOS)
    m = json.load(open(f"{D}/adaylar/scene_{sid:03d}/meta.json"))
    sec = 0
    for f in sorted(glob.glob(D + "/secimler/*.json")):
        for x in json.load(open(f))["selections"]:
            if x["scene_id"] == sid:
                sec = x["chosen"]
    c = [a for a in m["candidates"] if a["index"] != sec]
    return yukle((c or m["candidates"])[0]["full_url"])


def mavi(bg):
    """Diyagram zemini: parlak mavi geçiş + Roman yıldız dokusu (düz, gri ya da karanlık değil)."""
    g = Image.new("RGB", (1, 2)); g.putpixel((0, 0), (42, 84, 148)); g.putpixel((0, 1), (92, 132, 184))
    return Image.blend(g.resize((W, H), Image.BILINEAR), bg, 0.38)


def kayan(bg, t, T):
    return mavi(zoom(bg, 1.02 + .2 * t / max(T, 1), .5 - .08 * t / max(T, 1)))


def zoom(img, z, cx=.5, cy=.5):
    w, h = W / z, H / z
    x = min(max(0, cx * W - w / 2), W - w); y = min(max(0, cy * H - h / 2), H - h)
    return img.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))


# ---- ortak parçalar ---------------------------------------------------------------
def buyuk(c, t, ust, sayi, alt, a0=0.2, y=540, renk=AMBER):
    a = p(t, a0)
    c.panel((260, y - 230, 1660, y + 230), a, al=175)
    c.text(960, y - 150, ust, 56, TEAL, a)
    c.text(960, y, sayi, 190 if len(sayi) < 12 else 140, renk, a, "Bold")
    c.text(960, y + 160, alt, 52, WHITE, a)


def kart(c, t, kicker, baslik, satirlar, a0=0.2):
    a = p(t, a0)
    c.panel((200, 190, 1720, 890), a, al=205)
    c.text(270, 270, kicker, 44, TEAL, a, anchor="lm")
    c.line([(270, 320), (1650, 320)], AMBER, 6, a, p(t, a0, 1.0))
    for i, s in enumerate(baslik):
        c.text(270, 420 + i * 100, s, 84, WHITE, a, "SemiBold", "lm")
    for i, (s, at, col) in enumerate(satirlar):
        c.text(270, 440 + len(baslik) * 100 + i * 80, s, 52, col, p(t, at), anchor="lm")


def saat(c, x, y, r, frac, a=1.0):
    c.circle(x, y, r, fill=INK, outline=WHITE, width=10, a=a)
    for i in range(12):
        q = math.tau * i / 12
        c.line([(x + math.sin(q) * r * .82, y - math.cos(q) * r * .82), (x + math.sin(q) * r * .92, y - math.cos(q) * r * .92)], WHITE, 6, a)
    if frac > 0:
        c.d.pieslice((x - r * .72, y - r * .72, x + r * .72, y + r * .72), -90, -90 + 360 * frac, fill=AMBER + (int(210 * a),))


def egri(tur, x0=360, x1=1560, taban=850, n=120):
    pts = []
    for i in range(n + 1):
        u = i / n
        if tur == "transit":
            v = -90 * max(0, min(1, (0.14 - abs(u - .5)) / .05))
        else:
            v = 150 * (1 / (1 + ((u - .5) / .11) ** 2)) - 6
        pts.append((x0 + (x1 - x0) * u, taban - v))
    return pts


def parlaklik_cercevesi(c, a=1.0):
    c.panel((300, 640, 1620, 940), a, al=165)
    c.text(330, 680, "BRIGHTNESS", 46, TEAL, a, anchor="lm")


def mercek_halka(c, x, y, t, a):
    for k in range(3):
        r = 85 + 35 * k + 8 * math.sin(t * 3 - k)
        c.circle(x, y, r, outline=TEAL, width=5, a=a * (1 - .27 * k))


# ---- sahneler ---------------------------------------------------------------------
def ciz(sid, t, T, B):
    """B: hazırlık sözlüğü. -> (arka plan RGB, C)"""
    bg = B["bg"]; c = C()
    z = lambda k=.07, **kw: zoom(bg, 1 + k * t / T, **kw)
    if sid == 2:
        buyuk(c, t, "CAPTURED IN", "UNDER 1 DAY", "Roman's view of the Milky Way center"); out = z()
    elif sid == 4:
        out = zoom(bg, 1 + .35 * p(t, 0, 4), .5, .5)
        a = p(t, 4)
        c.circle(960, 540, 300 - 120 * p(t, 4, 1), outline=WHITE, width=12, a=a)
        c.panel((510, 790, 1410, 930), a); c.text(960, 835, "SUPERMASSIVE BLACK HOLE", 52, AMBER, a, "Bold"); c.text(960, 892, "not visible in the image", 40, WHITE, a)
    elif sid == 8:
        out = z(.05); a = p(t, .2); q = p(t, 3.5, 1.2)
        kucuk = bg.resize((720, 405))
        for k in (-2, -1, 1, 2, 0):
            x = 600 + int(k * 600 * q) - int(160 * p(t, 4.5, 3) * q); y = 338
            if k and q <= 0:
                continue
            out.paste((8, 16, 34), (x - 24, y - 70, x + 744, y + 475)); out.paste(kucuk, (x, y))
            for i in range(9):
                for yy in (y - 50, y + 425):
                    c.rect((x + i * 82, yy, x + i * 82 + 44, yy + 30), WHITE, 3, max(a * q, 0), WHITE)
        c.panel((560, 830, 1360, 940), 1); c.text(960, 885, "ONE PICTURE" if t < 3.5 else "ROMAN NEEDS A MOVIE", 56, WHITE, 1, "Bold")
    elif sid == 10:
        out = zoom(bg, 1 + .1 * p(t, 0, 3))
        n = int(28 * p(t, 2.5, 4.5))
        for i in range(n):
            x = 372 + (i % 7) * 168; y = 250 + (i // 7) * 150
            c.rect((x, y, x + 158, y + 140), WHITE if i < n - 1 else AMBER, 7)
        a = p(t, 2.5)
        c.panel((620, 880, 1300, 1000), a); c.text(960, 940, "28 fields", 64, AMBER, a, "Bold")
    elif sid == 11:
        out = z()
        buyuk(c, t, "DISTANCE TO THE GALACTIC CENTER", "26,000", "light-years (about)", y=420)
        c.circle(330, 850, 26, fill=TEAL); c.line([(330, 850), (1590, 850)], AMBER, 10, 1, p(t, .5, 3.5)); c.circle(1590, 850, 30, fill=AMBER, a=p(t, 3.8))
        c.panel((230, 895, 440, 965), 1); c.text(335, 930, "US", 40); c.panel((1460, 895, 1720, 965), 1); c.text(1590, 930, "CENTER", 40)
    elif sid == 13:
        out = kayan(bg, t, T); c.panel((180, 250, 1740, 800), 1, al=150)
        cols = [(70, 90, 255), (40, 180, 255), (60, 220, 130), (250, 225, 60), (255, 140, 40), (240, 50, 50)]
        a = p(t, .2)
        for i, col in enumerate(cols):
            c.rect((260 + i * 70, 430, 330 + i * 70, 610), col, 1, a, col)
        c.text(470, 670, "VISIBLE", 56, WHITE, a, "Bold")
        q = p(t, 4, 1.5)
        for i in range(int(98 * q)):
            col = (105, 112, 132) if (i // 3) % 2 else (70, 76, 96)
            c.rect((720 + i * 10, 430, 730 + i * 10, 610), col, 1, 1, col)
        c.line([(700, 405), (700, 635)], WHITE, 6, p(t, 4)); c.text(1210, 740, "invisible to your eyes", 36, WHITE, p(t, 5.5))
        c.text(1210, 670, "INFRARED", 56, AMBER, p(t, 4.5), "Bold")
        e = p(t, 6)
        c.line([(370, 330), (420, 292), (470, 280), (520, 292), (570, 330), (520, 368), (470, 380), (420, 368), (370, 330)], WHITE, 8, e)
        c.circle(470, 330, 26, fill=WHITE, a=e)
        c.text(620, 330, "Your eyes see only this part", 44, WHITE, e, anchor="lm")
    elif sid == 16:
        out = kayan(bg, t, T); a = p(t, .2)
        for x, ad, at in ((560, "ROMAN", .2), (1360, "HUBBLE", 1.0)):
            q = p(t, at)
            c.circle(x, 500, 270, fill=(150, 190, 225), outline=WHITE, width=14, a=q); c.circle(x, 500, 55, fill=INK, a=q)
            c.panel((x - 190, 800, x + 190, 920), q); c.text(x, 860, ad, 66, AMBER, q, "Bold")
            m = p(t, 3); c.line([(x - 270, 190), (x + 270, 190)], AMBER, 10, m, m); c.text(x, 135, "about 2.4 m", 56, WHITE, m, "Bold")
        c.person(960, 770, 410, WHITE, p(t, 5.5))
    elif sid == 17:
        q = p(t, 4, 2.2); out = z(.04)
        s = 1 + 2.2 * (1 - q)  # pull-out
        bw, bh = 120, 56  # 10 x 10 = en az 100 kat alan (NASA: "at least 100 times")
        if q > 0:
            fw, fh = bw * 10 * s, bh * 10 * s
            c.rect((960 - fw / 2, 540 - fh / 2, 960 + fw / 2, 540 + fh / 2), AMBER, 12, q)
        c.rect((960 - bw * s / 2, 540 - bh * s / 2, 960 + bw * s / 2, 540 + bh * s / 2), WHITE, 10, p(t, .5))
        e = p(t, .8) * max(0, 1 - 4 * q); c.panel((760, 640, 1160, 720), e); c.text(960, 680, "HUBBLE VIEW", 46, WHITE, e)
        y_ = max(0, (q - .5) * 2); c.panel((730, 540 + 45, 1190, 540 + 113), y_); c.text(960, 540 + 79, "HUBBLE VIEW", 40, WHITE, y_)
        c.panel((360, 160, 790, 240), q); c.text(575, 200, "ROMAN VIEW", 48, AMBER, q, "Bold")
        c.panel((560, 860, 1360, 970), p(t, 7.5)); c.text(960, 915, "at least 100\u00d7 the area", 66, AMBER, p(t, 7.5), "Bold")
    elif sid in (18, 19):
        out = kayan(bg, t, T); x0, y0, cw, ch = 312, 200, 54, 40
        c.panel((x0 - 40, y0 - 30, x0 + 24 * cw + 40, y0 + 18 * ch + 30), 1, al=140)
        if sid == 18:
            n = int(432 * p(t, 3, 4))
            for i in range(432):
                x = x0 + (i % 24) * cw; y = y0 + (i // 24) * ch
                c.rect((x + 3, y + 3, x + cw - 3, y + ch - 3), WHITE, 2, .45)
                if i < n:
                    c.rect((x + 3, y + 3, x + cw - 3, y + ch - 3), TEAL, 1, 1, TEAL)
            c.ust((610, 440, 1310, 660), p(t, 2.6)); c.text(960, 520, "432", 150, AMBER, p(t, 2.6), "Bold"); c.text(960, 625, "Hubble pointings", 46, WHITE, p(t, 2.6))
        else:
            for k, at in ((0, .2), (1, .9)):
                c.rect((x0 + k * 648 + 8, y0 + 8, x0 + (k + 1) * 648 - 8, y0 + 712), AMBER, 14, p(t, at))
                c.text(x0 + k * 648 + 324, y0 + 160, str(k + 1), 150, WHITE, p(t, at), "Bold")
            c.ust((610, 500, 1310, 700), p(t, 1.4)); c.text(960, 570, "2", 130, AMBER, p(t, 1.4), "Bold"); c.text(960, 660, "Roman pointings", 46, WHITE, p(t, 1.4))
    elif sid == 24:
        out = kayan(bg, t, T)
        baski = ImageOps.fit(bg, (900, 760), Image.LANCZOS); out.paste((246, 248, 255), (356, 136, 1284, 924)); out.paste(baski, (370, 150))
        floor = 924; h15 = 788; a = p(t, .3)
        c.line([(150, floor + 6), (1770, floor + 6)], WHITE, 10)
        c.line([(280, floor), (280, floor - h15)], AMBER, 10, a, a); c.panel((110, 470, 260, 610), a); c.text(185, 515, "15", 80, AMBER, a, "Bold"); c.text(185, 578, "feet", 40, WHITE, a)
        c.person(1500, floor, int(h15 * 6 / 15), WHITE, p(t, 1.2)); c.panel((1390, 500, 1610, 575), p(t, 1.4)); c.text(1500, 537, "6 ft", 48, WHITE, p(t, 1.4))
    elif sid == 27:
        out = z(.12); buyuk(c, t, "STARS IN THIS VIEW", "10,000,000+", "Large Magellanic Cloud")
    elif sid in (28, 45):
        out = kayan(bg, t, T)
        if sid == 28:
            k = .5 + .5 * math.sin(t * 2.6 - 1.57)
            c.star(960, 380, 100 + 55 * k)
            pts = [(360 + i * 10, 820 - 75 * math.sin(i * 10 / 1200 * math.tau * 2.4)) for i in range(121)]
            c.panel((300, 640, 1620, 930), 1, al=165); c.line(pts, TEAL, 10, 1, p(t, .2, T - .8))
            c.text(330, 680, "BRIGHTNESS", 46, TEAL, anchor="lm"); c.text(960, 140, "A STAR THAT BLINKS", 66, WHITE, 1, "Bold")
        else:
            flare = p(t, .4, 1.6) * (1 - p(t, 3, 2.4))
            c.star(960, 340, 40 + 130 * flare, AMBER, .35 + .65 * flare)
            pts = [(360 + i * 10, 850 - 180 * math.exp(-((i - 45) / (10 if i < 45 else 24)) ** 2)) for i in range(121)]
            parlaklik_cercevesi(c); c.line(pts, TEAL, 10, 1, p(t, .3, 5))
            s = p(t, 6)
            c.line([(1350, 640), (1350, 930)], WHITE, 8, s); c.rect((1290, 560, 1410, 630), WHITE, 8, s, INK, 14); c.circle(1350, 595, 22, outline=WHITE, width=7, a=s)
            c.panel((1180, 250, 1720, 410), s); c.text(1450, 300, "ONE SNAPSHOT", 48, AMBER, s, "Bold"); c.text(1450, 365, "misses the change", 40, WHITE, s)
    elif sid == 29:
        out = z(.04); kart(c, t, "NASA RELEASE  \u00b7  7 DECEMBER 2026", ["Variable stars", "caught winking"], [])
        for k in range(4):
            a = p(t, 3 + k * .5)
            if a > 0:
                x = 1180 + k * 60; y = 345 + k * 40
                out_fr = B["lmc"][k]
                c.fg.paste(ImageOps.expand(out_fr.resize((300, 300)), 8, WHITE).convert("RGBA"), (x - 80, y))
        c.text(270, 840, "Large Magellanic Cloud bar, imaged again and again", 46, AMBER, p(t, 6), anchor="lm")
    elif sid == 32:
        if t < 4:
            out = z(.25); c.panel((600, 880, 1320, 990), p(t, .5)); c.text(960, 935, "Abell 3128 galaxy cluster", 52, WHITE, p(t, .5))
        else:
            out = kayan(bg, t, T); c.panel((150, 270, 1770, 830), p(t, 4), al=170)
            c.line([(260, 620), (1660, 620)], WHITE, 8, p(t, 4), p(t, 4, 2))
            c.circle(260, 620, 24, fill=TEAL, a=p(t, 4)); c.text(260, 700, "us", 44, WHITE, p(t, 4))
            c.circle(470, 620, 24, fill=AMBER, a=p(t, 4.5)); c.text(520, 520, "galactic center", 44, AMBER, p(t, 4.5)); c.text(520, 450, "26,000 ly", 56, WHITE, p(t, 4.5), "Bold")
            c.circle(1660, 620, 34, fill=TEAL, a=p(t, 5.5))
            c.text(1470, 450, "about 800 million ly", 56, TEAL, p(t, 5.5), "Bold"); c.text(1500, 520, "Abell 3128", 44, WHITE, p(t, 5.5))
            c.text(960, 780, "NOT TO SCALE", 36, WHITE, p(t, 4.5))
    elif sid == 33:
        out = kayan(bg, t, T); c.panel((160, 250, 1760, 850), 1, al=160)
        for k in range(3):
            c.d.ellipse((260, 510 - 26 + k * 22, 440, 510 + 26 + k * 22), outline=WHITE + (255,), width=5) if k == 1 else None
        c.circle(350, 532, 30, fill=AMBER); c.line([(450, 532), (820, 532)], WHITE, 12, 1, p(t, .2, 1))
        c.line([(800, 700), (960, 390), (1120, 700), (800, 700)], TEAL, 12, p(t, .1))
        for i, col in enumerate([(240, 60, 60), (255, 140, 40), (250, 225, 60), (60, 220, 130), (40, 180, 255), (110, 100, 255)]):
            c.line([(1050, 560), (1660, 330 + i * 90)], col, 26, 1, p(t, 1.2 + i * .15, 1.2))
        c.text(960, 780, "SPECTRUM: light split into its colors", 56, WHITE, p(t, 2), "Bold")
    elif sid in (35, 40):
        out = kayan(bg, t, T); c.panel((160, 160, 1760, 940), 1, al=185)
        cx, cy = 820, 540
        yildiz = 1.0 if sid == 35 else 1 - p(t, 4, 1)
        maske = p(t, 4, 1.4) if sid == 35 else 1.0
        parlak = 1 - .75 * maske
        for r in (230, 180, 140):
            c.circle(cx, cy, r, outline=AMBER, width=10, a=yildiz * parlak * (1 - (r - 140) / 130))
        c.star(cx, cy, 105, AMBER, yildiz)
        mx = cx - 600 * (1 - maske)
        c.circle(mx, cy, 130, fill=(30, 44, 80), outline=TEAL, width=10, a=1 if maske > 0 else 0)
        c.text(cx, 865, "coronagraph mask", 44, TEAL, p(t, 4.5) if sid == 35 else 1)
        if sid == 35:
            a = p(t, 7)
            c.circle(1350, 430, 20, fill=WHITE, a=a); c.circle(1350, 430, 52, outline=WHITE, width=5, a=a)
            c.text(1350, 540, "faint object", 44, WHITE, a); c.text(1350, 600, "EXAMPLE, not Beta Carinae", 36, AMBER, a)
            c.text(cx, 225, "STAR GLARE" if t < 4 else "GLARE BLOCKED", 56, WHITE, p(t, .3), "Bold")
        else:
            a = p(t, 4.6)
            c.circle(1350, 430, 34, outline=WHITE, width=7, a=a); c.text(1350, 520, "a world with no star", 44, WHITE, a)
            c.text(cx, 225, "BLOCK THE STAR" if t < 4 else "NO STAR, NO GLARE", 56, WHITE, 1, "Bold")
            c.text(1350, 700, "?", 220, AMBER, p(t, 8), "Bold")
    elif sid == 37:
        out = z(.1); buyuk(c, t, "STARLIGHT BLOCKED", "> 99.9999%", "less than one millionth was left")
    elif sid == 38:
        out = z(.05); a = p(t, .6)
        c.line([(1420, 300), (1130, 450)], WHITE, 14, a, a); c.line([(1185, 385), (1130, 450), (1215, 462)], WHITE, 14, p(t, 1.15, .15))
        c.panel((1240, 170, 1810, 290), a); c.text(1525, 230, "leftover starlight", 52, AMBER, a, "Bold")
        c.panel((640, 900, 1280, 985), a); c.text(960, 942, "NOT A PLANET", 52, WHITE, a, "Bold")
    elif sid == 39:
        out = z(.05); kart(c, t, "NASA  \u00b7  7 DECEMBER 2026  \u00b7  BETA CARINAE", ["NO KNOWN PLANETS"], [])
        c.text(270, 560, "This is a TECHNOLOGY TEST", 68, AMBER, p(t, 3.5), "SemiBold", "lm")
        a = p(t, 7); c.line([(270, 700), (640, 700)], TEAL, 14, a, a); c.line([(600, 660), (645, 700), (600, 740)], TEAL, 14, p(t, 7.55, .15))
        c.text(700, 700, "direct imaging of faint planets", 52, WHITE, a, anchor="lm")
    elif sid == 42:
        out = z(.06); c.panel((150, 560, 1770, 930), 1)
        q = p(t, .5, 4.5)
        c.line([(260, 800), (1660, 800)], WHITE, 8); c.line([(260, 800), (1660, 800)], AMBER, 18, 1, q)
        c.circle(260 + 1400 * q, 800, 28, fill=AMBER)
        c.text(960, 660, "about 3 billion years", 110, AMBER, 1, "Bold")
        c.text(960, 870, "a galaxy merger, still going on", 46, WHITE)
        r = int(190 + 60 * p(t, 6, 1))
        ins = ImageOps.fit(B["fnx"], (2 * r, 2 * r), Image.LANCZOS)
        m = Image.new("L", (2 * r, 2 * r)); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
        out.paste(ins, (960 - r, 300 - r), m); c.circle(960, 300, r, outline=WHITE, width=10)
    elif sid == 43:
        out = z(.05); c.panel((200, 190, 1720, 890), 1, al=205)
        c.text(960, 280, "FORNAX A  \u00b7  NASA RELEASE", 44, TEAL)
        c.line([(270, 330), (1650, 330)], AMBER, 6)
        n = 0
        for i in range(4):
            a = p(t, 3 + i * .7, .4); n += a > .5
            x = 510 + i * 300
            c.circle(x, 520, 80, outline=WHITE, width=4, a=.3); c.star(x, 520, 52, AMBER, a, 10)
        c.text(960, 710, "4", 120, AMBER, p(t, 3), "Bold")
        c.text(960, 820, "a record four type Ia supernovae since 1980", 52, WHITE, p(t, .5))
    elif sid == 46:
        bg2 = B["bg2"] if t >= 6 else bg; out = zoom(bg2, 1 + .12 * t / T)
        a = p(t, 2)
        c.panel((200, 360, 1720, 720), a)
        c.text(960, 440, "THE ANSWER FOR OUR GALAXY", 44, TEAL, a)
        c.text(960, 545, "Galactic Bulge", 100, WHITE, a, "Bold"); c.text(960, 650, "Time-Domain Survey", 84, AMBER, a, "SemiBold")
    elif sid == 47:
        out = kayan(bg, t, T); c.panel((180, 230, 1740, 850), 1, al=185)
        c.text(960, 320, "FIVE-YEAR PRIMARY MISSION", 56, TEAL, 1, "Bold")
        for i in range(5):
            c.rect((270 + i * 278, 420, 270 + i * 278 + 266, 520), WHITE, 6, p(t, .2 + i * .2))
            c.text(403 + i * 278, 470, f"year {i + 1}", 40, WHITE, p(t, .2 + i * .2))
        c.text(960, 660, "438", 200, AMBER, p(t, 3), "Bold")
        c.text(960, 800, "days set for this survey", 50, WHITE, p(t, 3))
    elif sid == 48:
        out = z(.05)
        for i in range(6):
            x = 420 + (i % 3) * 370; y = 300 + (i // 3) * 250
            on = int(t * 2.2) % 6 == i
            c.rect((x, y, x + 340, y + 220), AMBER if on else WHITE, 14 if on else 5, p(t, .3 + i * .1))
        a = p(t, 3); saat(c, 1680, 250, 150, .2 * p(t, 3, 2), a); c.panel((1545, 420, 1815, 500), a); c.text(1680, 460, "12 minutes", 46, AMBER, a, "Bold")
    elif sid == 50:
        out = zoom(B["bg2"] if t >= 6 else bg, 1 + .08 * t / T); a = p(t, .3)
        c.panel((140, 640, 1520, 960), a)
        c.text(210, 725, "JESSICA LU", 100, WHITE, a, "Bold", "lm")
        c.text(210, 825, "Astronomy professor, UC Berkeley", 52, AMBER, p(t, 3.8), anchor="lm")
        c.text(210, 900, "Co-spokesperson, Roman Science Collaboration", 44, TEAL, p(t, 4.2), anchor="lm")
    elif sid == 52:
        out = z(.07); kart(c, t, "JESSICA LU  \u00b7  NASA RELEASE, 7 DECEMBER 2026", ["\u201cWe have some photos,", "but not many movies", "of this region.\u201d"], [])
    elif sid == 56:
        out = z(.05); c.panel((200, 190, 1720, 890), 1, al=205)
        pts = []
        for k in range(3):
            x = 290 + k * 340
            pts += [(x, 380), (x + 120, 380), (x + 150, 480), (x + 210, 480), (x + 240, 380), (x + 340, 380)]
        c.line(pts, TEAL, 10, 1, p(t, .2, 2))
        c.rect((1420, 340, 1560, 480), WHITE, 10, p(t, 2.2), r=18); c.text(1490, 410, "?", 96, AMBER, p(t, 2.2), "Bold")
        c.text(960, 640, "Repeating dip = strong evidence", 76, WHITE, p(t, .5), "Bold")
        c.text(960, 770, "Extra confirmation usually needed", 60, AMBER, p(t, 2.2))
    elif sid == 57:
        out = z(.1); buyuk(c, t, "PLANETS FROM TRANSITS", "100,000", "expected by NASA")
        a = p(t, 6, .3)
        c.panel((730, 830, 1190, 960), a, AMBER, 255); c.text(960, 895, "FORECAST", 72, WHITE, a, "Bold")
    elif sid in (55, 58, 60, 62, 64, 66, 82):
        out = kayan(bg, t, T); c.panel((160, 110, 1760, 960), 1, al=170)
        sx, sy = 960, 340
        if sid == 55:
            gx = 560 + 800 * p(t, 7, 6.5); ortu = max(0, min(1, (190 - abs(gx - 960)) / 90)) if t > 7 else 0
            c.star(sx, sy, 130, AMBER, p(t, .2))
            if t > 7:
                c.circle(gx, sy, 58, fill=INK, outline=TEAL, width=7)
            parlaklik_cercevesi(c, p(t, 4))
            tam = egri("transit")
            frac = .33 * p(t, 4, 3) + .67 * p(t, 7, 6.5)
            c.line(tam, TEAL, 10, p(t, 4), frac)
            if t > 11:
                c.circle(960, 935 - 0, 0)
                c.circle(960, 880, 80 + 15 * math.sin(t * 4), outline=AMBER, width=6, a=p(t, 11) * (1 - p(t, 14)))
            c.text(960, 590, "TRANSIT", 72, WHITE, p(t, 14), "Bold")
        elif sid == 58:
            eski = 1 - p(t, 11, 1)
            if eski > .02:
                c.d.ellipse((sx - 420, sy - 95, sx + 420, sy + 95), outline=TEAL + (int(230 * eski),), width=6)
            c.star(sx, sy, 130, AMBER)
            c.circle(sx - 420 * math.cos(t * .55), sy + 95 * math.sin(t * .55), 46, fill=INK, outline=TEAL, width=7, a=eski)
            x = a = p(t, 5.5) * eski
            c.line([(sx - 300, sy - 60), (sx - 180, sy + 60)], AMBER, 16, a); c.line([(sx - 300, sy + 60), (sx - 180, sy - 60)], AMBER, 16, a)
            gelen = p(t, 11, 3)
            if t > 11:
                ox = 260 + 420 * gelen
                c.circle(ox, sy, 62, fill=INK, outline=WHITE, width=9)
                mercek_halka(c, ox, sy, t, p(t, 20, 1))
                c.text(ox, sy + 215, "no star of its own", 44, WHITE, p(t, 16), "Medium")
            parlaklik_cercevesi(c); c.line(egri("transit"), TEAL, 8, .55 * (1 - p(t, 11)) + .2)
        elif sid in (60, 66):
            gx = 500 + 920 * p(t, .3, T * .75 if sid == 60 else 3)
            c.star(sx, sy, 110 + 55 * max(0, 1 - ((gx - 960) / 220) ** 2), AMBER)
            c.circle(gx, sy, 55, fill=INK, outline=WHITE, width=8); mercek_halka(c, gx, sy, t, .8)
            parlaklik_cercevesi(c)
            if sid == 60:
                c.line(egri("transit"), TEAL, 6, .45); c.text(1390, 905, "transit, for contrast", 46, TEAL, 1)
                c.line(egri("mercek"), AMBER, 12, 1, p(t, .3, T * .75))
                c.text(960, 580, "MICROLENSING", 72, WHITE, p(t, 4), "Bold")
            else:
                c.line(egri("mercek"), AMBER, 12, 1, p(t, .3, 3))
                a = p(t, 3.5)
                c.circle(960, 702, 46 + 10 * math.sin(t * 5), outline=WHITE, width=8, a=a)
                c.text(1270, 720, "the signal", 52, WHITE, a, "Bold")
        elif sid == 62:
            k = 0 if t < 2.5 else (1 if t < 5 else 2)
            ad = ["a planet", "a black hole", "an ordinary star"][k]
            c.star(sx, sy, 150, AMBER)
            if k == 0:
                c.circle(520, sy, 62, fill=(70, 130, 200), outline=WHITE, width=8)
            elif k == 1:
                c.circle(520, sy, 62, fill=(0, 0, 0), outline=AMBER, width=12)
            else:
                c.star(520, sy, 62, TEAL)
            mercek_halka(c, 520, sy, t, .8)
            c.text(520, sy + 215, ad, 60, WHITE, 1, "Bold")
            parlaklik_cercevesi(c); c.line(egri("mercek"), AMBER, 12, 1, p(t, .2, 1.5))
        elif sid == 64:
            c.star(sx, sy, 140, AMBER)
            c.circle(720, sy, 62, fill=(70, 130, 200), outline=WHITE, width=8); mercek_halka(c, 720, sy, t, 1)
            c.text(720, sy + 215, "a lone planet", 60, WHITE, p(t, .5), "Bold")
            parlaklik_cercevesi(c); c.line(egri("mercek"), AMBER, 12, 1, p(t, .2, 2))
        else:  # 82
            gx = 420 + 540 * p(t, 4, 3.5)
            par = max(p(t, .6, 1.5) * .5, p(t, 4.5, 3))
            c.star(sx, sy, 90 + 50 * par, AMBER)
            if t > 4:
                c.star(gx - 40 * p(t, 4, 3.5), sy, 55, TEAL, p(t, 4))
                c.text(gx - 40, sy + 250, "an ordinary star in front?", 46, WHITE, p(t, 5))
            parlaklik_cercevesi(c); c.line(egri("mercek"), AMBER, 12, 1, p(t, .5, T - 1.5))
    elif sid == 59:
        out = kayan(bg, t, T); c.panel((160, 160, 1760, 940), 1, al=170)
        q = p(t, 3, 3); lx = 420 + 640 * q; yak = max(0, 1 - ((lx - 1060) / 260) ** 2) if t > 3 else 0
        g = 1 + .7 * yak * (1 - .4 * p(t, 8.5, .5))
        c.line([(1060, 670), (1060, 880)], WHITE, 16); c.line([(960, 886), (1160, 886)], WHITE, 16)
        c.d.polygon([(960, 670), (1160, 670), (1110, 550), (1010, 550)], fill=AMBER + (255,), outline=WHITE + (255,))
        for i in range(9):
            a_ = math.pi * (1 + i / 8)
            c.line([(1060 + math.cos(a_) * 150 * g, 550 + math.sin(a_) * 120 * g), (1060 + math.cos(a_) * 215 * g, 550 + math.sin(a_) * 180 * g)], AMBER, int(10 * g), 1)
        if t > 3:
            c.circle(lx, 570, 190, outline=TEAL, width=20); c.line([(lx - 135, 705), (lx - 300, 870)], TEAL, 36)
        c.text(960, 200, "THE LENS PASSES, THE LIGHT SWELLS", 56, WHITE, p(t, .5), "Bold")
    elif sid == 63:
        out = z(.1) if t < 7 else zoom(B["bg2"], 1 + .1 * p(t, 9, 2))
        if t < 9:
            buyuk(c, t, "PLANETS FROM MICROLENSING", "1,000+", "expected by NASA")
            a = p(t, 4, .3); c.panel((730, 830, 1190, 960), a, AMBER, 255); c.text(960, 895, "FORECAST", 72, WHITE, a, "Bold")
        else:
            a = p(t, 9); r = 70 + 70 * p(t, 9, 2)
            c.circle(960, 520, r + 24, fill=WHITE, a=a * .9); c.circle(960, 520, r, fill=INK, a=a)
            c.panel((560, 740, 1360, 860), a); c.text(960, 800, "the strangest: no star at all", 50, AMBER, a, "Bold")
    elif sid == 67:
        out = z(.05); n = int(400 * p(t, .3, 2.8))
        c.panel((160, 130, 1760, 950), 1, al=165)
        for i in range(n):
            c.circle(260 + (i % 40) * 36, 430 + (i // 40) * 40, 12, fill=TEAL)
        c.text(960, 230, "ONE STUDY: ROMAN COULD FIND", 46, TEAL)
        c.text(960, 340, "400", 150, AMBER, 1, "Bold")
        c.text(960, 845, "rogue planets with Earth-like masses", 48, WHITE)
        c.text(960, 915, KAYNAK11, 36, TEAL)
    elif sid == 68:
        out = z(.05); c.panel((200, 190, 1720, 890), 1, al=205)
        c.text(960, 270, "HOW DO PLANETS FORM?", 60, WHITE, 1, "Bold"); c.text(960, 345, "NASA expects rogue planets to help narrow the models", 42, TEAL)
        for i, ad in enumerate("ABC"):
            y = 470 + i * 140; sil = p(t, 2.5 + i * .8) if i != 1 else 0
            c.line([(500, y), (800, y), (1050, 610), (1300, 610)], AMBER if i == 1 else TEAL, 14, 1 - .75 * sil, p(t, .3, 2))
            c.text(380, y, f"model {ad}", 46, WHITE, 1 - .65 * sil)
        c.text(1480, 610, "EXPECTED", 48, AMBER, p(t, 3), "Bold")
        c.text(960, 840, KAYNAK11, 36, TEAL)
    elif sid == 70:
        out = zoom(bg, 1 + .15 * t / T); a = p(t, .4)
        c.circle(960, 540, 150 + 8 * math.sin(t * 3), outline=WHITE, width=12, a=a)
        c.panel((560, 760, 1360, 940), a); c.text(960, 815, "GIANT BLACK HOLE", 60, AMBER, a, "Bold"); c.text(960, 890, "position marker, not a picture of it", 38, WHITE, a)
    elif sid == 71:
        out = kayan(bg, t, T); c.circle(960, 540, 150 - 80 * p(t, .2, 1.2), outline=AMBER if t > .8 else WHITE, width=12)
        c.text(960, 170, "CENTER OF THE GALAXY", 56, WHITE, p(t, .2), "Bold")
        for i in range(90):
            a = p(t, 3 + i * .03, 1.2)
            q = i * 2.39996; r = 105 + 190 * ((i * 37) % 90) / 90; rr = r + (1 - a) * 500
            c.circle(960 + math.cos(q) * rr * 1.25, 540 + math.sin(q) * rr * .8, 12, fill=INK, outline=WHITE, width=4, a=a)
        a = p(t, 7)
        c.panel((360, 830, 1560, 990), a); c.text(960, 885, "HUNDREDS to THOUSANDS ?", 72, AMBER, a, "Bold"); c.text(960, 955, "expected, positions illustrative", 36, WHITE, a)
    elif sid == 73:
        out = z(.05)
        for x, ad, yanik, alt in ((520, "EXPECTATION", True, "a clump of black holes"), (1400, "DETECTION", False, "none yet")):
            a = p(t, .3 if yanik else 1.0)
            c.panel((x - 400, 300, x + 400, 780), a, al=215)
            c.text(x, 400, ad, 72, AMBER if yanik else WHITE, a, "Bold")
            c.circle(x, 560, 80, fill=AMBER if yanik else None, outline=AMBER if yanik else WHITE, width=10, a=a)
            c.text(x, 710, alt, 46, WHITE, a if yanik else p(t, 4))
    elif sid == 74:
        out = bg.copy()
        for x, ad in ((1010, "NEW PLANET"), (1650, "DARK ENERGY RESULT")):
            a = p(t, 3)
        w = 2560 // 5 - 30
        kutular = []
        n = 9
        for j in (7, 8):
            satir = 1; adet = 4; sutun = j - 5
            x = (2560 - adet * (w + 30)) // 2 + 15 + sutun * (w + 30); y = 60 + satir * 680
            kutular.append(((x * .75), y * .75, (x + w) * .75, (y + 640) * .75))
        for box, ad in zip(kutular, ("NEW PLANET", "DARK ENERGY|RESULT")):
            a = p(t, 3); cx = (box[0] + box[2]) / 2; cy = (box[1] + box[3]) / 2
            c.panel(box, a, al=215)
            satir = ad.replace(" ", "|").split("|")
            for i, s in enumerate(satir):
                c.text(cx, cy - 110 + i * 66, s, 54, WHITE, a, "Bold")
            c.text(cx, cy + 130, "not yet", 54, AMBER, a)
    elif sid == 76:
        out = kayan(bg, t, T); c.panel((160, 260, 1760, 830), 1, al=185)
        c.star(360, 540, 80, AMBER); c.text(360, 720, "Sun", 46)
        c.circle(1080, 540, 46, fill=(80, 150, 235), outline=WHITE, width=7); c.text(1080, 720, "Earth", 46)
        a = p(t, .8); c.line([(450, 540), (1030, 540)], WHITE, 5, .7); c.line([(1140, 540), (1500, 540)], AMBER, 10, 1, p(t, .4, 1.2))
        c.rect((1510, 505, 1590, 575), TEAL, 8, a, INK); c.line([(1470, 540), (1510, 540)], TEAL, 12, a); c.line([(1590, 540), (1630, 540)], TEAL, 12, a)
        c.text(1550, 720, "Roman at L2", 46, TEAL, a); c.text(1320, 440, "about 1 million miles", 46, AMBER, a, "Bold")
        c.text(960, 320, "NOT TO SCALE", 36, WHITE)
    elif sid == 77:
        out = z(.05); kart(c, t, "NASA ROMAN BLOG  \u00b7  11 DECEMBER 2026", ["Orbital insertion burn", "complete: arrival at L2"], [])
        c.text(270, 700, "Full science operations", 52, TEAL, p(t, 1.5), anchor="lm")
        c.text(270, 800, "by 1 January 2027", 88, AMBER, p(t, 4), "Bold", "lm")
    elif sid == 79:
        out = zoom(bg, 1.15 - .12 * p(t, 5, 2.5))
        for x, ad, at in ((440, "PLANETS", .4), (960, "STARLESS WORLDS", 1.4), (1480, "UNSEEN BLACK HOLES", 3)):
            a = p(t, at); y = 500 + 14 * math.sin(t * 1.5 + x)
            c.circle(x, y, 140, fill=INK, outline=AMBER if x > 1200 else TEAL if x < 700 else WHITE, width=12, a=a)
            c.text(x, y, "?", 150, WHITE, a, "Bold")
            c.panel((x - 250, 690, x + 250, 780), a); c.text(x, 735, ad, 40, WHITE, a, "Bold")
    elif sid == 80:
        out = kayan(bg, t, T); c.panel((140, 260, 1780, 850), 1, al=190)
        c.line([(260, 540), (1660, 540)], WHITE, 10, 1, p(t, .2, 5))
        for x, ust, alt, at, col in ((420, "11 DEC 2026", "NASA update", -.6, TEAL), (1120, "BY 1 JAN 2027", "full science operations", 4, AMBER)):
            a = p(t, at); c.circle(x, 540, 34, fill=col, a=a); c.text(x, 430, ust, 62, col, a, "Bold"); c.text(x, 650, alt, 42, WHITE, a)
        a = p(t, 7.5); c.line([(1500, 500), (1660, 540), (1500, 580)], AMBER, 14, a)
        c.panel((660, 730, 1260, 830), a, AMBER, 255); c.text(960, 780, "STILL AHEAD", 60, WHITE, a, "Bold")
    elif sid == 81:
        out = zoom(B["bg2"] if t >= 4 else bg, 1 + .1 * t / T)
        saat(c, 960, 470, 280, .2 * p(t, .3, 3.5), p(t, .2))
        c.panel((700, 800, 1220, 960), 1); c.text(960, 880, "12 MIN", 120, AMBER, 1, "Bold")
    else:
        raise SystemExit(f"sahne {sid} tanımsız")
    return out, c


SAHNELER = [2, 4, 8, 10, 11, 13, 16, 17, 18, 19, 24, 27, 28, 29, 32, 33, 35, 37, 38, 39, 40, 42, 43, 45, 46, 47, 48, 49, 50, 52, 55, 56, 57, 58,
            59, 60, 62, 63, 64, 66, 67, 68, 70, 71, 73, 74, 76, 77, 79, 80, 81, 82]


def hazirlik(sid):
    if sid == 49:
        return {}
    B = {"bg": arka(sid)}
    if sid == 74:
        B["bg"] = yukle(K + "izgara_74.jpg")
    if sid in (46, 50, 63, 81):
        B["bg2"] = ikinci(sid)
    if sid == 42:
        B["fnx"] = arka(41)
    if sid == 29:
        fr = []
        for k in range(4):
            f = K + f"lmc29_{k}.jpg"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(5 + 1.3 * k), "-i", K + "lmc.mp4", "-vf",
                            "crop=iw*0.42:ih*0.745:iw*0.52:ih*0.13,scale=360:360", "-frames:v", "1", f], check=True)
            fr.append(Image.open(f).convert("RGB"))
        B["lmc"] = fr
    return B


def kare(sid, t, T, B):
    del KUTU[:]
    out, c = ciz(sid, t, T, B)
    out = out.convert("RGBA")
    if sid in KUCULT:
        k, ox, oy = KUCULT[sid]; boy = (int(W * k), int(H * k))
        for kat in (c.pl, c.fg):
            im = Image.new("RGBA", (W, H)); im.paste(kat.resize(boy, Image.LANCZOS), (ox, oy)); out.alpha_composite(im)
        KUTU[:] = [(ox + x0 * k, oy + y0 * k, ox + x1 * k, oy + y1 * k, s) for x0, y0, x1, y1, s in KUTU]
    else:
        out.alpha_composite(c.pl); out.alpha_composite(c.fg)
    if sid == 74:  # ızgara küçültülür: sayaç görüntülerin ve yazıların üstüne binmez
        k = .72; zemin = Image.new("RGBA", (W, H), tuple(out.getpixel((3, 3))))
        ox, oy = int(W * (1 - k) / 2), 206
        zemin.paste(out.resize((int(W * k), int(H * k)), Image.LANCZOS), (ox, oy)); out = zemin
        KUTU[:] = [(ox + x0 * k, oy + y0 * k, ox + x1 * k, oy + y1 * k, s) for x0, y0, x1, y1, s in KUTU]
    return out.convert("RGB")


def dilim(T, hedef):
    L = T * 1.6 + 1.5 - 4.5; bg = arka(49); tmp = K + "g_049.mp4"; son = K + "g_049b.mp4"
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-an"]
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "15", "-i", "-", "-vf", "fps=30", *enc, tmp], stdin=subprocess.PIPE)
    for i in range(int(L * 15)):
        t = i / 15; c = C(); out = zoom(bg, 1 + .08 * t / L).convert("RGBA")
        for k in range(6):
            x = 330 + k * 215; on = int(t * 2) % 6 == k
            c.rect((x, 330, x + 190, 750), AMBER if on else WHITE, 16 if on else 6, p(t, .2 + .12 * k))
        c.panel((610, 820, 1310, 940), p(t, .4)); c.text(960, 880, "CHOSEN SLICES", 64, AMBER, p(t, .4), "Bold")
        out.alpha_composite(c.pl); out.alpha_composite(c.fg); pr.stdin.write(out.convert("RGB").tobytes())
    pr.stdin.close(); assert pr.wait() == 0
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-t", "4.5", "-i", K + "klip_049.mp4", "-i", tmp, "-filter_complex",
                    "[0:v]fps=30,scale=1920:1080,setsar=1[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", *enc, son], check=True)
    os.replace(son, hedef)
    return 49


def yaz(sid):
    T = float(PLAN[sid]["duration_s"]); L = min(30.0, T * 1.6 + 1.5); B = hazirlik(sid)
    if sid == 49:
        return dilim(T, hedef=f"{D}/assets/scene_049.mp4")
    kes = sid == 35  # 8.0 sn'de gerçek koronagraf filmine kesme
    if kes:
        L = 8.0
    hedef = f"{D}/assets/scene_{sid:03d}.mp4"; tmp = K + f"g_{sid:03d}.mp4"
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart"]
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "15", "-i", "-",
                           "-vf", "fps=30", *enc, tmp], stdin=subprocess.PIPE)
    for i in range(int(L * 15)):
        pr.stdin.write(kare(sid, i / 15, T, B).tobytes())
    pr.stdin.close()
    assert pr.wait() == 0
    if kes:
        kuyruk = max(4.0, T * 1.6 + 1.5 - L); e = K + "kes35.png"
        c = C(); c.panel((560, 30, 1360, 105), 1); c.text(960, 68, "PROCESSED DATA ANIMATION", 40)
        im = Image.new("RGBA", (W, H)); im.alpha_composite(c.pl); im.alpha_composite(c.fg); im.save(e)
        bgp = K + "kes35bg.jpg"; arka(35).save(bgp, quality=93)
        ikin = K + "kes35b.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", bgp, "-i", K + "cor.mp4", "-i", e, "-filter_complex",
                        "[1:v]scale=828:828:flags=neighbor,fps=30,pad=840:840:6:6:white,tpad=stop_mode=clone:stop_duration=30[p];[0:v]fps=30[b];[b][p]overlay=(W-w)/2:125[x];[x][2:v]overlay[v]",
                        "-map", "[v]", "-t", f"{kuyruk:.2f}", *enc, ikin], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-i", ikin, "-filter_complex",
                        "[0:v]setsar=1[a];[1:v]setsar=1[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", *enc, hedef], check=True)
    else:
        os.replace(tmp, hedef)
    if os.path.exists(f"{D}/assets/scene_{sid:03d}.jpg"):
        os.remove(f"{D}/assets/scene_{sid:03d}.jpg")
    return sid


if __name__ == "__main__":
    arg = sys.argv[1:]
    if arg and arg[0] == "ornek":
        imgs = []
        for sid in (map(int, arg[1].split(",")) if len(arg) > 1 else SAHNELER):
            T = float(PLAN[sid]["duration_s"]); im = kare(sid, T * .93, T, hazirlik(sid)).resize((480, 270))
            ImageDraw.Draw(im).text((6, 4), str(sid), font=F(26, "Bold"), fill=(255, 0, 255)); imgs.append(im)
        for n in range(0, len(imgs), 18):
            S = Image.new("RGB", (1440, 270 * 6), "gray")
            for i, im in enumerate(imgs[n:n + 18]):
                S.paste(im, ((i % 3) * 480, (i // 3) * 270))
            S.save(K + f"ornek_{n // 18 + 1}.png")
    else:
        ids = list(map(int, arg[0].split(","))) if arg else SAHNELER
        with Pool(4) as pool:
            print("GRAFİK KLİPLERİ:", len(pool.map(yaz, ids, chunksize=1)))
