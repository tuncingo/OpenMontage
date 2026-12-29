#!/usr/bin/env python3
"""EP01A Nvidia 60s documentary pilot: self-contained Python + FFmpeg pipeline.

    python3 build.py               # reuse audio/voiceover.mp3 + subtitles.srt if present
    python3 build.py --regen-voice # call edge-tts again

Everything is written inside the folder that holds this script.
"""
import argparse
import asyncio
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLIPS, CARDS, AUDIO, OUTPUT = (ROOT / n for n in ("clips", "cards", "audio", "output"))
WORK = OUTPUT / "work"

W, H, FPS = 1920, 1080, 30
SR = 48000
VOICE, RATE, PITCH = "en-US-AndrewMultilingualNeural", "+0%", "+0Hz"
SCENE_EDGES = (0.0, 0.25, 0.50, 0.75, 0.85, 1.0)
FINAL = OUTPUT / "EP01A_Nvidia_60s_Pilot_FINAL.mp4"

SCRIPT = (
    "Today, this company powers the entire artificial intelligence revolution. "
    "Its value has crossed trillions of dollars. Yet thirty years ago, it was thirty days "
    "away from ceasing to exist. It was 1996. Nvidia had just launched its first graphics "
    "chip, the NV1\u2014and it was a complete disaster. Sales flatlined. Half the staff had "
    "to be laid off. The bank account was nearly empty. CEO Jensen Huang faced an impossible "
    "choice. He had to walk into a meeting with Sega's leadership, admit his chip couldn't "
    "work for their new console, and ask for the impossible: Pay us the rest of the contract "
    "anyway, or we die. Against all business logic, Sega wrote a five-million-dollar check. "
    "That single decision bought Nvidia six months of life\u2014and quietly changed the "
    "future of modern computing forever."
)


def run(cmd):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"FAILED: {' '.join(map(str, cmd))}\n{p.stderr[-3000:]}")
    return p


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", path]).stdout.strip())


# ---------------------------------------------------------------- step 1
def check_deps():
    missing = [b for b in ("ffmpeg", "ffprobe") if not shutil.which(b)]
    if missing:
        sys.exit(f"Missing system binaries: {missing}")
    pkgs = {"edge_tts": "edge-tts", "PIL": "pillow", "numpy": "numpy", "scipy": "scipy"}
    need = [pip for mod, pip in pkgs.items() if not importlib.util.find_spec(mod)]
    if need:
        run([sys.executable, "-m", "pip", "install", "-r", ROOT / "requirements.txt"])
    for d in (CLIPS, CARDS, AUDIO, OUTPUT, WORK):
        d.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- step 2
def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def make_cues(words):
    """words: [(start, end, text)] from edge-tts. Returns short, punctuated cues."""
    # Re-attach punctuation from the source script to each spoken word.
    pos, items = 0, []
    for start, end, word in words:
        i = SCRIPT.find(word, pos)
        if i < 0:
            items.append([start, end, word])
            continue
        j = i + len(word)
        k = j
        while k < len(SCRIPT) and SCRIPT[k] in ".,:;!?\u2014":
            k += 1
        gap = SCRIPT[pos:i].strip()
        if gap and items:  # text edge-tts did not report as a word
            items[-1][2] += " " + gap
        items.append([start, end, SCRIPT[i:k]])
        pos = k

    cues, cur = [], []
    for n, item in enumerate(items):
        cur.append(item)
        text = " ".join(c[2] for c in cur).replace("\u2014 ", "\u2014")
        nxt = items[n + 1][2] if n + 1 < len(items) else ""
        sentence_end = text.endswith((".", "!", "?"))
        soft_break = text.endswith((",", ":", "\u2014")) and len(text) >= 24
        too_long = len(text) + 1 + len(nxt) > 46
        if not nxt or sentence_end or soft_break or too_long:
            cues.append([cur[0][0], cur[-1][1], text])
            cur = []
    for i, cue in enumerate(cues):  # hold each cue briefly, never overlap
        limit = cues[i + 1][0] if i + 1 < len(cues) else cue[1] + 0.4
        cue[1] = min(cue[1] + 0.25, limit)
    return cues


async def synthesize(mp3):
    import ssl

    import edge_tts
    from edge_tts import communicate

    # Behind a TLS-inspecting proxy, trust its CA too (verification stays on).
    ca = os.environ.get("SSL_CERT_FILE")
    ctx = getattr(communicate, "_SSL_CTX", None)
    if ca and isinstance(ctx, ssl.SSLContext):
        ctx.load_verify_locations(ca)
    tts = edge_tts.Communicate(SCRIPT, VOICE, rate=RATE, pitch=PITCH, boundary="WordBoundary",
                               proxy=os.environ.get("HTTPS_PROXY"))
    words = []
    part = mp3.with_suffix(".part")
    with open(part, "wb") as f:
        async for chunk in tts.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 1e7
                words.append((start, start + chunk["duration"] / 1e7, chunk["text"]))
    part.replace(mp3)
    return words


def voiceover(regen):
    mp3, srt = AUDIO / "voiceover.mp3", AUDIO / "subtitles.srt"
    if regen or not (mp3.exists() and srt.exists()):
        words = asyncio.run(synthesize(mp3))
        srt.write_text("".join(
            f"{i}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n\n"
            for i, (a, b, t) in enumerate(make_cues(words), 1)), encoding="utf-8")
    return mp3, srt


# ---------------------------------------------------------------- step 3
def font(size, weight="Bold"):
    from PIL import ImageFont
    for p in (f"/usr/share/fonts/opentype/inter/InterDisplay-{weight}.otf",
              f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'' if weight == 'Regular' else '-Bold'}.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def tracked(draw, text, fnt, cx, y, fill, tracking):
    widths = [draw.textlength(c, font=fnt) for c in text]
    x = cx - (sum(widths) + tracking * (len(text) - 1)) / 2
    for c, w in zip(text, widths):
        draw.text((x, y), c, font=fnt, fill=fill, anchor="ls")
        x += w + tracking


def vignette_mask(strength):
    import numpy as np
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    return (1.0 - strength * np.clip(r, 0, 1) ** 2.2)[..., None]


def card_crash(path):
    from PIL import Image, ImageDraw, ImageFilter
    img = Image.new("RGB", (W, H), "#0D0F12")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill="#1A1E24", width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill="#1A1E24", width=1)
    # Positions leave room for the 1.10x zoom and the burned-in subtitles.
    d.text((150, 92), "1996", font=font(128), fill="#FFFFFF")
    d.text((156, 244), "NV1 LAUNCH FAILURE", font=font(40, "SemiBold"), fill="#8A919C")

    pts = [(260, 420), (390, 385), (500, 415), (620, 360), (730, 400), (840, 390),
           (930, 470), (1010, 445), (1110, 560), (1200, 540), (1310, 660), (1410, 645),
           (1520, 700), (1640, 715)]
    area = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(area).polygon(pts + [(1640, 730), (260, 730)], fill=(255, 59, 48, 30))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).line(pts, fill=(255, 59, 48, 150), width=26, joint="curve")
    img = Image.alpha_composite(img.convert("RGBA"), area)
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
    d = ImageDraw.Draw(img)
    d.line([(260, 730), (1660, 730)], fill="#3A414B", width=2)
    d.line(pts, fill="#FF3B30", width=10, joint="curve")
    ex, ey = pts[-1]
    d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill="#FF3B30")

    text, f = "30 DAYS OF CASH LEFT", font(46)
    half = d.textlength(text, font=f) / 2 + 44
    d.rounded_rectangle([W / 2 - half, 770, W / 2 + half, 862], radius=12, fill="#FFD60A")
    d.text((W / 2, 816), text, font=f, fill="#000000", anchor="mm")
    img.save(path)


def card_check(path):
    import numpy as np
    from PIL import Image, ImageDraw
    base = np.array(Image.new("RGB", (W, H), "#0A0C0F"), np.float32)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    lift = np.exp(-(((x - W / 2) / 700) ** 2 + ((y - 480) / 380) ** 2))
    base = (base + lift[..., None] * np.array([10, 13, 16])) * vignette_mask(0.55)
    noise = np.random.default_rng(2).uniform(-0.8, 0.8, (H, W, 1))  # anti-banding
    img = Image.fromarray(np.clip(base + noise, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 455), "$5,000,000", font=font(250), fill="#FFFFFF", anchor="mm")
    d.rounded_rectangle([W / 2 - 430, 640, W / 2 + 430, 646], radius=3, fill="#00E676")
    tracked(d, "THE CHECK THAT SAVED NVIDIA", font(40, "SemiBold"), W / 2, 735, "#B9C0CA", 9)
    img.save(path)


# ---------------------------------------------------------------- step 4
X264_MID = ["-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p"]


def card_clip(png, out, frames):
    # Supersample before zoompan so the slow zoom does not shimmer.
    z = f"1+0.10*on/{max(frames - 1, 1)}"
    vf = (f"scale={W * 3}:{H * 3}:flags=lanczos,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS},"
          "format=yuv420p")
    run(["ffmpeg", "-y", "-i", png, "-vf", vf, "-frames:v", frames, *X264_MID, out])


def real_clip(src, out, frames):
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},"
          "eq=contrast=1.08:brightness=-0.04:saturation=0.92,vignette=PI/5,setsar=1,format=yuv420p")
    run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", src, "-an", "-vf", vf,
         "-frames:v", frames, *X264_MID, out])


def pipe_frames(out, frames, render):
    import numpy as np
    vig = vignette_mask(0.6)
    grain = np.random.default_rng(5).normal(0, 1.3, (H + 64, W + 64, 1)).astype(np.float32)
    log = WORK / "encode.log"
    with open(log, "w") as err:
        p = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *X264_MID, str(out)],
            stdin=subprocess.PIPE, stderr=err)
        for i in range(frames):
            a = np.asarray(render(i / FPS, i / max(frames - 1, 1)), np.float32) * vig
            dy, dx = (i * 17) % 64, (i * 31) % 64
            p.stdin.write(np.clip(a + grain[dy:dy + H, dx:dx + W], 0, 255).astype(np.uint8).tobytes())
        p.stdin.close()
        if p.wait():
            sys.exit(f"Encoding {out.name} failed:\n{log.read_text()[-2000:]}")


def glow_add(img, layer, radius):
    """Add a layer plus its bloom on top of img (blur at quarter size for speed)."""
    from PIL import Image, ImageChops, ImageFilter
    bloom = layer.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(radius / 4)).resize((W, H))
    return ImageChops.add(ImageChops.add(img, bloom), layer)


def datacenter(t, p):
    """One-point-perspective server aisle with blinking status lights."""
    import numpy as np
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), "#07090D")
    lights = Image.new("RGB", (W, H), "black")
    d, l = ImageDraw.Draw(img), ImageDraw.Draw(lights)
    rng = np.random.default_rng(11)
    cx, cy, focal = W / 2, H / 2 - 20, 900

    def proj(x, y, z):
        return (cx + focal * x / z, cy + focal * y / z)

    travel = t * 0.45
    first = int(travel // 1.0)
    for k in range(first + 22, first - 1, -1):  # far to near
        z0, z1 = k - travel + 0.6, k - travel + 1.5
        if z0 < 0.35:
            continue
        fade = max(0.0, 1 - z0 / 22) ** 1.6
        seed = np.random.default_rng(1000 + k)
        for side in (-1, 1):
            x = side * 1.7
            quad = [proj(x, -1.6, z0), proj(x, -1.6, z1), proj(x, 1.3, z1), proj(x, 1.3, z0)]
            d.polygon(quad, fill=(int(8 + 14 * fade), int(10 + 18 * fade), int(15 + 26 * fade)),
                      outline=(int(20 + 40 * fade), int(26 + 52 * fade), int(36 + 70 * fade)))
            for row in range(14):
                y = -1.45 + row * 0.2
                d.line([proj(x, y, z0), proj(x, y, z1)], fill=(int(28 * fade), int(38 * fade), int(52 * fade)))
                for col in range(3):
                    phase, speed = seed.uniform(0, 6.28), seed.uniform(1.5, 6)
                    if math.sin(t * speed + phase) < -0.1:
                        continue
                    px, py = proj(x, y + 0.09, z0 + 0.15 + col * 0.11)
                    r = max(1.0, 9 / z0)
                    base = (40, 220, 140) if seed.random() < 0.3 else (50, 150, 255)
                    l.ellipse([px - r, py - r, px + r, py + r], fill=tuple(int(c * fade) for c in base))
        for lx in (-0.55, 0.55):  # ceiling light strips
            l.line([proj(lx, -1.6, z0), proj(lx, -1.6, z0 + 0.55)],
                   fill=(int(70 * fade), int(110 * fade), int(160 * fade)), width=max(1, int(10 / z0)))
        d.line([proj(-1.7, 1.3, z0), proj(1.7, 1.3, z0)],
               fill=(int(30 * fade), int(44 * fade), int(62 * fade)), width=2)
    for x in np.linspace(-1.7, 1.7, 7):  # floor guides
        d.line([proj(x, 1.3, 0.6), proj(x, 1.3, 22)], fill=(20, 30, 44), width=2)
    for _ in range(90):  # drifting dust
        x0, y0, s = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 26)
        x, y = (x0 + t * s * 0.4) % W, (y0 - t * s) % H
        l.point((x, y), fill=(70, 90, 120))
    return glow_add(img, lights, 22)


def boardroom(t, p):
    """Night boardroom: blinds, long table, silhouettes, slow push-in."""
    import numpy as np
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), "#090A0D")
    d = ImageDraw.Draw(img)
    light = Image.new("RGB", (W, H), "black")
    l = ImageDraw.Draw(light)
    wx0, wy0, wx1, wy1 = 520, 130, 1400, 560
    for i, y in enumerate(range(wy0, wy1, 34)):
        v = 1 - abs((y - (wy0 + wy1) / 2) / (wy1 - wy0))
        l.rectangle([wx0, y, wx1, y + 17], fill=(int(30 * v), int(44 * v), int(66 * v)))
    for x in (wx0 + 293, wx0 + 586):
        l.rectangle([x, wy0, x + 12, wy1], fill="black")
    img = glow_add(img, light, 60)
    d = ImageDraw.Draw(img)
    d.polygon([(700, 640), (1220, 640), (1660, 1080), (260, 1080)], fill="#12141A")
    d.line([(700, 640), (1220, 640)], fill="#3B4A60", width=3)
    d.line([(700, 640), (260, 1080)], fill="#232C3A", width=3)
    d.line([(1220, 640), (1660, 1080)], fill="#232C3A", width=3)
    d.polygon([(905, 645), (1015, 645), (1090, 1080), (830, 1080)], fill="#181D27")  # reflection

    def person(x, y, s, lean):
        x += lean
        d.ellipse([x - 34 * s, y - 118 * s, x + 34 * s, y - 40 * s], fill="#030405")
        d.rounded_rectangle([x - 70 * s, y - 42 * s, x + 70 * s, y + 90 * s], radius=int(42 * s), fill="#030405")
        d.arc([x - 34 * s, y - 118 * s, x + 34 * s, y - 40 * s], 200, 340, fill="#4C5E7A", width=3)

    breathe = math.sin(t * 0.9) * 3
    for x, y, s in ((660, 700, 1.05), (545, 815, 1.35), (380, 960, 1.75)):
        person(x, y, s, breathe)
    person(960, 610, 0.95, -breathe)
    for x, y, s in ((1270, 700, 1.05), (1395, 815, 1.35)):
        person(x, y, s, -breathe * 0.7)
    lamp = Image.new("RGB", (W, H), "black")
    ImageDraw.Draw(lamp).ellipse([925, 795, 995, 815], fill=(150, 112, 60))
    img = glow_add(img, lamp, 90)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(4)
    for _ in range(70):
        x0, y0, s = rng.uniform(500, 1420), rng.uniform(100, 700), rng.uniform(3, 14)
        d.point(((x0 + t * s) % W, y0 + math.sin(t * 0.5 + x0) * 8), fill=(80, 92, 112))
    zoom = 1.0 + 0.08 * p
    cw, ch = W / zoom, H / zoom
    return img.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))


def gpu_macro(t, p):
    """Macro view of a chip die: traces, pulses, core grid."""
    import numpy as np
    from PIL import Image, ImageDraw
    S = 2400
    img = Image.new("RGB", (S, S), "#06090A")
    glow = Image.new("RGB", (S, S), "black")
    d, g = ImageDraw.Draw(img), ImageDraw.Draw(glow)
    rng = np.random.default_rng(21)
    c = S / 2
    for i in range(128):
        side, off = i % 4, -430 + (i // 4) * 28
        bend = rng.uniform(70, 420)
        slant = math.copysign(abs(off) * 0.8, off)
        pts = [(470, off), (470 + bend, off), (470 + bend + abs(slant), off + slant), (1300, off + slant)]
        rot = [lambda a, b: (a, b), lambda a, b: (-b, a), lambda a, b: (-a, -b), lambda a, b: (b, -a)][side]
        pts = [(c + rot(a, b)[0], c + rot(a, b)[1]) for a, b in pts]
        d.line(pts, fill=(22, 58, 52), width=6, joint="curve")
        lens = [math.dist(pts[k], pts[k + 1]) for k in range(3)]
        pos = (t * rng.uniform(220, 520) + rng.uniform(0, 2000)) % sum(lens)
        for k, ln in enumerate(lens):
            if pos <= ln:
                f = pos / ln
                x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f
                y = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f
                g.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(80, 255, 170))
                break
            pos -= ln
    d.rounded_rectangle([c - 470, c - 470, c + 470, c + 470], radius=30, fill="#10151A", outline="#4A5A66", width=5)
    d.rounded_rectangle([c - 370, c - 370, c + 370, c + 370], radius=12, fill="#0B1013", outline="#2E3B44", width=3)
    for i in range(10):
        for j in range(10):
            x, y = c - 345 + i * 70, c - 345 + j * 70
            wave = max(0.0, math.sin(t * 2.2 - (i + j) * 0.55)) ** 4
            d.rectangle([x, y, x + 60, y + 60], fill=(16, 28 + int(60 * wave), 30 + int(36 * wave)),
                        outline=(38, 62, 66))
            if wave > 0.6:
                g.rectangle([x + 22, y + 22, x + 38, y + 38], fill=(0, int(170 * wave), int(100 * wave)))
    from PIL import ImageChops, ImageFilter
    bloom = glow.resize((S // 4, S // 4)).filter(ImageFilter.GaussianBlur(5)).resize((S, S))
    img = ImageChops.add(ImageChops.add(img, bloom), glow)
    angle = math.radians(-14 + 7 * p)
    scale = 1.0 / (1.25 + 0.3 * p)  # source pixels per output pixel
    ca, sa = math.cos(angle) * scale, math.sin(angle) * scale
    data = (ca, -sa, c - ca * W / 2 + sa * H / 2, sa, ca, c - sa * W / 2 - ca * H / 2)
    out = img.transform((W, H), Image.AFFINE, data, resample=Image.BILINEAR)
    # Shallow depth of field: sharp centre band, soft top and bottom.
    soft = out.filter(ImageFilter.GaussianBlur(5))
    y = np.linspace(-1, 1, H)
    mask = np.tile((np.clip((np.abs(y) - 0.3) / 0.55, 0, 1) * 255).astype(np.uint8)[:, None], (1, W))
    return Image.composite(soft, out, Image.fromarray(mask))


# ---------------------------------------------------------------- step 5
def sfx_bed(path, total, edges):
    import numpy as np
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    n = int(round(total * SR))
    t = np.arange(n) / SR
    rng = np.random.default_rng(1996)
    mix = np.zeros(n)
    _, t1, t2, t3, t4, _ = edges

    def span(a, b):
        return slice(max(0, int(a * SR)), min(n, int(b * SR)))

    def env(m, attack, release):
        e = np.ones(m)
        a, r = min(m, int(attack * SR)), min(m, int(release * SR))
        e[:a] *= np.linspace(0, 1, a)
        e[m - r:] *= np.linspace(1, 0, r)
        return e

    def noise(m, cutoff):
        x = sosfilt(butter(4, cutoff, "low", fs=SR, output="sos"), rng.standard_normal(m))
        return x / (np.abs(x).max() + 1e-9)

    def add(a, sig):
        i = int(a * SR)
        m = min(len(sig), n - i)
        mix[i:i + m] += sig[:m]

    def drone(a, b, gain, release):
        s = span(a, b)
        x = t[s]
        tone = (np.sin(2 * np.pi * 41.2 * x) + 0.55 * np.sin(2 * np.pi * 41.55 * x)
                + 0.35 * np.sin(2 * np.pi * 82.4 * x) + 0.12 * np.sin(2 * np.pi * 123.6 * x))
        tone *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.17 * x)
        add(a, gain * (tone / 2 + 0.25 * noise(len(x), 180)) * env(len(x), 1.5, release))

    def impact(a, f0, f1, decay, length, gain):
        x = np.arange(int(length * SR)) / SR
        freq = f1 + (f0 - f1) * np.exp(-x * 9)
        phase = 2 * np.pi * np.cumsum(freq) / SR
        body = np.sin(phase) + 0.3 * np.sin(2 * phase)
        click = noise(len(x), 900) * np.exp(-x * 30)
        add(a, gain * (body * np.exp(-x / decay) + 0.5 * click) * env(len(x), 0.003, 0.3))

    # Scene 1: sub-bass drone, then a clean 0.5 s drop to silence.
    drone(0, t1 - 0.5, 0.55, 0.04)
    # Scene 2: low boom, then a quiet bed.
    impact(t1, 90, 36, 1.1, 3.5, 1.0)
    drone(t1 + 1.0, t2 + 0.5, 0.22, 1.0)
    # Scene 3: tense pulse (accelerating loudness) and riser.
    step = 60 / 100
    for k, a in enumerate(np.arange(t2, t3 - 0.3, step / 2)):
        ramp = (a - t2) / (t3 - t2)
        impact(a, 110, 55, 0.07, 0.25, (0.25 + 0.35 * ramp) * (1.0 if k % 2 == 0 else 0.5))
    drone(t2, t3 - 0.12, 0.2, 0.1)
    rise_len = min(5.0, (t3 - t2) * 0.6)
    x = np.arange(int((rise_len - 0.12) * SR)) / SR
    k = x / x[-1]
    sweep = np.sin(2 * np.pi * np.cumsum(120 * (8 ** k)) / SR)
    hiss = sosfilt(butter(2, [500, 4000], "band", fs=SR, output="sos"), rng.standard_normal(len(x)))
    add(t3 - rise_len, (0.14 * sweep + 0.22 * hiss) * k ** 2.5 * env(len(x), 0.01, 0.06))
    # Scene 4: deep hit on the check, tail tapering into scene 5.
    impact(t3, 75, 32, 2.2, min(7.0, total - t3), 1.15)
    drone(t3 + 0.2, total, 0.28, max(1.5, total - t4))

    mix = sosfilt(butter(2, 25, "high", fs=SR, output="sos"), mix)
    mix *= env(n, 0.05, 1.2)
    mix *= 0.89 / (np.abs(mix).max() + 1e-9)
    mix[span(t1 - 0.5, t1)] = 0.0
    wavfile.write(path, SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16))


def mix_audio(voice, bed, out, total):
    graph = (f"[0:a]aresample={SR},aformat=channel_layouts=stereo[v];"
             f"[1:a]volume=-18dB[s];[v][s]amix=inputs=2:duration=longest:normalize=0,"
             f"atrim=0:{total:.3f}")
    norm = "loudnorm=I=-14:TP=-1.5:LRA=11"
    base = ["ffmpeg", "-y", "-hide_banner", "-i", voice, "-i", bed, "-filter_complex"]
    log = run(base + [f"{graph},{norm}:print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(log[log.rindex("{"):log.rindex("}") + 1])
    second = (f"{norm}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
              f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
              f":offset={m['target_offset']}:linear=true")
    run(base + [f"{graph},{second},aresample={SR}", "-ar", SR, "-ac", "2", out])


def loudness(path):
    log = run(["ffmpeg", "-hide_banner", "-i", path, "-vn", "-af", "ebur128=peak=true",
               "-f", "null", "-"]).stderr
    summary = log[log.rindex("Summary:"):]
    return {"integrated_lufs": float(re.search(r"I:\s+(-?[\d.]+)", summary).group(1)),
            "true_peak_dbtp": float(re.search(r"Peak:\s+(-?[\d.]+)", summary).group(1))}


# ---------------------------------------------------------------- step 6
def ass_from_srt(srt, ass):
    """Convert to ASS so subtitle size and margins are in real 1920x1080 pixels."""
    def ts(s):
        h, m, rest = s.split(":")
        sec, ms = rest.split(",")
        return f"{int(h)}:{m}:{sec}.{int(ms) // 10:02}"

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Doc,Inter Display,54,&H00FFFFFF,&H00101010,&H80000000,-1,1,3,1,2,160,160,58

[Events]
Format: Layer, Start, End, Style, Text
"""
    events = []
    for block in srt.read_text(encoding="utf-8").strip().split("\n\n"):
        lines = block.splitlines()
        a, b = lines[1].split(" --> ")
        events.append(f"Dialogue: 0,{ts(a)},{ts(b)},Doc,{{\\fad(80,60)}}{' '.join(lines[2:])}")
    ass.write_text(head + "\n".join(events) + "\n", encoding="utf-8")


def assemble(segments, audio, srt, frames):
    listing = WORK / "concat.txt"
    listing.write_text("".join(f"file '{s.name}'\n" for s in segments))
    ass = WORK / "subtitles.ass"
    ass_from_srt(srt, ass)
    escaped = str(ass).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listing, "-i", audio,
         "-vf", f"subtitles='{escaped}',format=yuv420p", "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
         "-r", FPS, "-frames:v", frames, "-c:a", "aac", "-b:a", "192k", "-ar", SR,
         "-movflags", "+faststart", FINAL])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--regen-voice", action="store_true")
    args = ap.parse_args()

    check_deps()
    mp3, srt = voiceover(args.regen_voice)
    total = duration(mp3)
    frames = round(total * FPS)
    cuts = [round(f * frames) for f in SCENE_EDGES]
    edges = [c / FPS for c in cuts]
    print(f"Voiceover T = {total:.3f}s -> {frames} frames; scene cuts at "
          + ", ".join(f"{e:.2f}s" for e in edges))

    crash, check = CARDS / "card_01_1996_crash.png", CARDS / "card_02_5million_check.png"
    card_crash(crash)
    card_check(check)

    plan = [("clip_01_datacenter.mp4", datacenter), (None, crash),
            ("clip_02_boardroom.mp4", boardroom), (None, check), ("clip_03_gpu_macro.mp4", gpu_macro)]
    segments, status = [], {}
    for i, (name, fallback) in enumerate(plan):
        n, out = cuts[i + 1] - cuts[i], WORK / f"seg_{i + 1}.mp4"
        if name is None:
            card_clip(fallback, out, n)
            status[f"scene_{i + 1}"] = f"card {fallback.name}"
        elif (CLIPS / name).exists():
            real_clip(CLIPS / name, out, n)
            status[f"scene_{i + 1}"] = f"real footage {name}"
        else:
            pipe_frames(out, n, fallback)
            status[f"scene_{i + 1}"] = f"PLACEHOLDER ({name} missing)"
        segments.append(out)
        print(f"  segment {i + 1}: {n} frames, {status[f'scene_{i + 1}']}")

    bed, mixed = AUDIO / "sfx_bed.wav", WORK / "mix.wav"
    sfx_bed(bed, total, edges)
    mix_audio(mp3, bed, mixed, frames / FPS)
    assemble(segments, mixed, srt, frames)

    report = {"output": str(FINAL.relative_to(ROOT)), "voiceover_seconds": round(total, 3),
              "video_seconds": round(duration(FINAL), 3),
              "size_mb": round(FINAL.stat().st_size / 1e6, 2), **loudness(FINAL), "scenes": status}
    (OUTPUT / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
