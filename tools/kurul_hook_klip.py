#!/usr/bin/env python3
"""Cut the hook / cutaway clips of a Shorts plan from the downloaded source videos and remove ragged black edges (tools/kurul_kenar.py).

shorts_plani.json, per gorsel_plan beat:  "clip": {"src": "assets/scene_003.mp4" | "kaynak/svs31343_PIA26552_1080p.mp4",
                                                   "start": 5.0, "dur": 2.5, "url": "<source URL, downloaded when src is missing>"}
and "asset": "kisa/<name>.mp4" (relative to bolumler/<kod>/assets/). Output: assets/<asset> (silent, 1920x1080 or source size).
Everything stays local (assets/*.mp4 and kaynak/ are git-ignored).   Usage: python3 tools/kurul_hook_klip.py <kod>"""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import kurul_kenar  # noqa: E402


def main(kod):
    d = os.path.join(ROOT, "bolumler", kod)
    sp = json.load(open(os.path.join(d, "shorts_plani.json"), encoding="utf-8"))
    seen = set()
    for sh in sp["shorts"]:
        for g in sh.get("gorsel_plan", []):
            c = g.get("clip")
            if not c or g["asset"] in seen:
                continue
            seen.add(g["asset"])
            src = os.path.join(d, c["src"])
            if not os.path.exists(src):
                if not c.get("url"):
                    sys.exit(f"HATA: kaynak yok ve url verilmemiş: {src}")
                os.makedirs(os.path.dirname(src), exist_ok=True)
                subprocess.run(["curl", "-sL", "-m", "600", "-A", "Mozilla/5.0", "-o", src, c["url"]], check=True)
                # source identity check (kurul_arakare.dogrula logic): downloaded size = Content-Length of the URL
                r = subprocess.run(["curl", "-sIL", "-m", "60", "-A", "Mozilla/5.0", c["url"]], capture_output=True, text=True).stdout.lower().splitlines()
                cl = [int(x.split()[1]) for x in r if x.startswith("content-length:") and x.split()[1].isdigit()]
                if not cl or cl[-1] != os.path.getsize(src):
                    sys.exit(f"HATA: kaynak doğrulaması başarısız {src}: dosya {os.path.getsize(src)} B, URL {cl[-1] if cl else '?'} B")
                print(f"KAYNAK DOĞRULANDI: {c['src']} = {os.path.getsize(src)} B (Content-Length ile eşleşti)")
            out = os.path.join(d, "assets", g["asset"])
            os.makedirs(os.path.dirname(out), exist_ok=True)
            raw = out + ".raw.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(c["start"]), "-t", str(c["dur"]), "-i", src, "-an", "-c:v", "libx264",
                            "-crf", "14", "-pix_fmt", "yuv420p", raw], check=True)
            o = kurul_kenar.kirp_video(raw, out)
            os.remove(raw)
            assert o["black_void_px_in_window_all_frames"] == 0 and o["frames_in"] == o["frames_out"], f"{g['asset']}: kenarda siyah piksel kaldı"
            print(f"KLİP: {g['asset']} ← {c['src']} @{c['start']}s +{c['dur']}s, kenar zoom x{o['zoom']}, siyah piksel {o['black_edge_px_union_before']}→0")


if __name__ == "__main__":
    main(sys.argv[1])
