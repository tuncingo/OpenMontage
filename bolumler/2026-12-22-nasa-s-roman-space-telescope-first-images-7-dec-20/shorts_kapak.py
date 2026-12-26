#!/usr/bin/env python3
"""Dikey Short kapakları (1080x1920): shorts_kapak.json + assets/ek/ -> shorts/kapak_<n>.jpg. Karartma yok; yazının arkasında yalnızca yumuşak gölge."""
import json, os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

D = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/opentype/inter/InterDisplay-%s.otf"
ORANGE = (255, 106, 0)


def main():
    plan = json.load(open(D + "/shorts_kapak.json", encoding="utf-8"))
    plan = plan.get("shorts") or plan.get("covers") if isinstance(plan, dict) else plan
    os.makedirs(D + "/shorts", exist_ok=True)
    for c in plan:
        im = Image.open(f"{D}/assets/ek/{c['background']}").convert("RGB")
        s = max(1080 / im.width, 1920 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im = im.crop(((im.width - 1080) // 2, (im.height - 1920) // 2, (im.width - 1080) // 2 + 1080, (im.height - 1920) // 2 + 1920))
        im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.1)).enhance(1.15 if ImageStat.Stat(im.convert("L")).mean[0] < 90 else 1.04)
        anahtar = c["keyword"].upper()
        satirlar = []
        for w in c["text"].upper().split():  # one word per line; short words share a line
            if satirlar and w != anahtar and anahtar not in satirlar[-1].split() and len(satirlar[-1] + w) <= 8:
                satirlar[-1] += " " + w
            else:
                satirlar.append(w)
        yazi = []
        y = 420
        for t in satirlar:
            italik = t == anahtar
            boy = 250
            while True:
                font = ImageFont.truetype(F % ("BlackItalic" if italik else "ExtraBold"), boy)
                if font.getlength(t) <= 760:  # safe width x 96..900
                    break
                boy -= 6
            yazi.append((t, font, italik, 96 + (804 - font.getlength(t)) / 2, y))
            y += int(boy * 1.08)
        golge = Image.new("L", im.size, 0)
        gd = ImageDraw.Draw(golge)
        for t, font, _, x, yy in yazi:
            gd.text((x, yy), t, font=font, fill=255, stroke_width=26, stroke_fill=255)
        golge = golge.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * .72))
        im = Image.composite(Image.new("RGB", im.size, (5, 7, 12)), im, golge)
        isik = Image.new("RGBA", im.size, (0, 0, 0, 0))
        idr = ImageDraw.Draw(isik)
        for t, font, italik, x, yy in yazi:
            if italik:
                idr.text((x, yy), t, font=font, fill=ORANGE + (255,), stroke_width=12, stroke_fill=ORANGE + (255,))
        im = Image.alpha_composite(im.convert("RGBA"), isik.filter(ImageFilter.GaussianBlur(22)))
        d = ImageDraw.Draw(im)
        for t, font, italik, x, yy in yazi:
            d.text((x, yy), t, font=font, fill=ORANGE if italik else (255, 255, 255), stroke_width=3, stroke_fill=(5, 7, 12))
        im.convert("RGB").save(f"{D}/shorts/kapak_{c['n']}.jpg", quality=92)
        im.convert("RGB").save(f"{D}/shorts/kapak_{c['n']}.png")
        print("kapak", c["n"], c["text"], "luma", round(ImageStat.Stat(im.convert("L")).mean[0], 1))


if __name__ == "__main__":
    main()
