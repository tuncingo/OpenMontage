"""Üç kapak (1280x720), gerçek NASA/ESA karelerinden; yapay zekâ görseli yok. kapak.py <kare klasörü: t.png tam tutulma, d.png elmas yüzük, m.png Hubble Mars> <çıktı klasörü>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
K, O = sys.argv[1:3]; S = 2; W, H = 1280 * S, 720 * S
def f(b, ad="ExtraBold"): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{ad}.otf", b * S)
def zemin(src, en, dx, dy, kazan, renk=(1, 1, 1), kes=300):
    im = Image.open(f"{K}/{src}").convert("RGB"); h = round(en * im.height / im.width); im = im.resize((en * S, h * S), Image.LANCZOS)
    a = np.asarray(im).astype(float) / 255; a = np.clip((a - .085) / .9, 0, 1) ** (1 / kazan) * np.array(renk); m = np.clip(np.arange(a.shape[1]) / (kes * S), 0, 1); a *= (m * m * (3 - 2 * m))[None, :, None]
    Z = np.zeros((H, W, 3)); Z[:] = np.array([8, 16, 40]) / 255; x0, y0 = dx * S, dy * S; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + a.shape[1]), min(H, y0 + a.shape[0]); P = a[ya - y0:yb - y0, xa - x0:xb - x0]; Z[ya:yb, xa:xb] = 1 - (1 - Z[ya:yb, xa:xb]) * (1 - P); return Image.fromarray((Z * 255).astype("uint8"))
def yaz(im, x, y, t, b, r="#FFFFFF", ad="ExtraBold"):
    g = Image.new("RGBA", im.size); ImageDraw.Draw(g).text((x * S, y * S), t, font=f(b, ad), fill=(0, 0, 0, 230), anchor="ls"); im.paste(Image.new("RGB", im.size), (0, 0), g.filter(ImageFilter.GaussianBlur(14 * S)).getchannel("A")); ImageDraw.Draw(im).text((x * S, y * S), t, font=f(b, ad), fill=r, anchor="ls")
def kayit(im, ad): im.resize((1280, 720), Image.LANCZOS).save(f"{O}/{ad}.jpg", quality=93)
im = zemin("t.png", 1280, 290, 0, 1.6, (1, .93, .84), 330); yaz(im, 50, 205, "ABOUT", 78, "#22D3EE"); yaz(im, 38, 455, "6:22", 250); yaz(im, 50, 575, "OF DARKNESS", 78, "#FF8A2B"); kayit(im, "kapak_1_6-22")
im = zemin("m.png", 1500, 210, -60, 1.25, kes=10); d = ImageDraw.Draw(im)
yaz(im, 50, 190, "WHICH", 130); yaz(im, 50, 325, "DATE", 130); yaz(im, 50, 460, "SLIPS?", 140, "#FF8A2B")
y = 585 * S; d.line([(50 * S, y), (1230 * S, y)], fill="#22D3EE", width=8 * S)
for x in (110, 380): d.ellipse([(x - 24) * S, y - 24 * S, (x + 24) * S, y + 24 * S], fill="#22D3EE")
for x in range(650, 1000, 44): d.line([(x * S, y), ((x + 24) * S, y)], fill="#FF8A2B", width=14 * S)
d.polygon([(1010 * S, y - 44 * S), (1090 * S, y), (1010 * S, y + 44 * S)], fill="#FF8A2B"); d.ellipse([(610 - 24) * S, y - 24 * S, 634 * S, y + 24 * S], outline="#FF8A2B", width=8 * S); kayit(im, "kapak_2_which-date")
im = zemin("d.png", 1280, 300, 0, 1.35, (1, .93, .82), 380); yaz(im, 44, 330, "2027", 220); yaz(im, 52, 440, "MOON", 92, "#22D3EE"); yaz(im, 52, 540, "HIDES SUN", 92, "#FF8A2B"); kayit(im, "kapak_3_moon-hides-sun")
