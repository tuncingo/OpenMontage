#!/usr/bin/env python3
"""Pre-render contact sheets: one frame every 3 s of the planned timeline (production.json + assets/), 36 frames per sheet,
with the mean luma of the picture per frame (labels excluded). Writes bolumler/<kod>/kontak/kontak_N.jpg and prints frame-0/mean/p10/low-luma
frames. Pictures plus on-screen labels (no graphics) and without Ken-Burns motion, so it is a planning check, not the section D render check.
Usage: python3 tools/kurul_kontak.py <kod>
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None


def main(kod, step=3, cols=6, per=36):
    d = os.path.join("bolumler", kod)
    p = json.load(open(os.path.join(d, "production.json"), encoding="utf-8"))
    sc, total = p["scenes"], p["total_duration_s"]
    os.makedirs(os.path.join(d, "kontak"), exist_ok=True)

    def frame(s, off):
        v = s.get("video")
        path = os.path.join(d, v["file"] if isinstance(v, dict) and v.get("file") else s["image"]["file"])
        if path.endswith(".mp4"):
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{off:.2f}", "-i", path,
                            "-frames:v", "1", "-q:v", "3", "/tmp/_kontak.jpg"], check=True)
            return Image.open("/tmp/_kontak.jpg").convert("RGB")
        im = Image.open(path).convert("RGB")
        fx = (s.get("image") or {}).get("focus_x") or .5
        W, H = im.size
        tw = min(W, int(H * 16 / 9))
        x0 = int(max(0, min(W - tw, fx * W - tw / 2)))
        return im.crop((x0, 0, x0 + tw, H))

    frames, t = [], 0.0
    while t < total:
        s = next((x for x in sc if x["start_s"] <= t < x["start_s"] + x["duration_s"]), sc[-1])
        im = frame(s, max(0, t - s["start_s"])).resize((384, 216))
        im0 = im.copy()
        off = t - s["start_s"]
        dd = ImageDraw.Draw(im)
        for o in s.get("overlays") or []:  # on-screen labels so the sheet shows ILLUSTRATION / EARTH / CONTEXT tags
            if float(o.get("in_s", 0)) <= off < float(o.get("out_s", 99)):
                y = {"top": 6, "center": 100, "lower-third": 160}.get(o.get("position"), 196)
                dd.rectangle((4, y - 1, 4 + 5.6 * len(o["text"]) + 6, y + 12), fill=(0, 0, 0))
                dd.text((7, y), o["text"], fill=(255, 255, 255))
        g = list(im0.convert("L").resize((64, 36)).tobytes())
        frames.append((t, s["id"], im, sum(g) / len(g)))
        t += step
    for pi in range(0, len(frames), per):
        chunk = frames[pi:pi + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 384, rows * 236), (255, 255, 255))
        dr = ImageDraw.Draw(sheet)
        for i, (tt, sid, im, L) in enumerate(chunk):
            x, y = (i % cols) * 384, (i // cols) * 236
            sheet.paste(im, (x, y))
            dr.text((x + 4, y + 218), f"{int(tt // 60)}:{int(tt % 60):02d}  sahne {sid}  luma {L:.0f}", fill=(0, 0, 0))
        sheet.save(os.path.join(d, "kontak", f"kontak_{pi // per + 1}.jpg"), quality=85)
    Ls = [f[3] for f in frames]
    print(f"KONTAK: {len(frames)} kare · kare0 {Ls[0]:.0f} · ort {sum(Ls)/len(Ls):.1f} · p10 {sorted(Ls)[len(Ls)//10]:.0f} · min {min(Ls):.0f}")
    low = [(int(f[0]), f[1], round(f[3])) for f in frames if f[3] < 45]
    print("düşük luma (<45):", low)


def video_kontak(kod, step=3, cols=6, per=36):
    """Post-render contact sheets from bolumler/<kod>/final.mp4 -> kontak_render/kontak_N.jpg (a frame every `step` s, real luma)."""
    d = os.path.join("bolumler", kod)
    v = os.path.join(d, "final.mp4")
    out = os.path.join(d, "kontak_render")
    os.makedirs(out, exist_ok=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"fps=1/{step},scale=384:216", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    n = 384 * 216 * 3
    fr = [Image.frombytes("RGB", (384, 216), raw[i:i + n]) for i in range(0, len(raw) - n + 1, n)]
    for pi in range(0, len(fr), per):
        chunk = fr[pi:pi + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 384, rows * 236), (255, 255, 255))
        dr = ImageDraw.Draw(sheet)
        for i, im in enumerate(chunk):
            tt = (pi + i) * step
            g = list(im.convert("L").resize((64, 36)).tobytes())
            x, y = (i % cols) * 384, (i // cols) * 236
            sheet.paste(im, (x, y))
            dr.text((x + 4, y + 218), f"{tt // 60}:{tt % 60:02d}  luma {sum(g) / len(g):.0f}", fill=(0, 0, 0))
        sheet.save(os.path.join(out, f"kontak_{pi // per + 1}.jpg"), quality=85)
    print(f"RENDER KONTAK: {len(fr)} kare -> {out}")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--video":
        video_kontak(sys.argv[1])
    else:
        main(sys.argv[1])
