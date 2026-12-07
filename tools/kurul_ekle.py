#!/usr/bin/env python3
"""Add hand-picked REAL images as scene candidates (for pictures the NASA Image Library API does not index,
e.g. PIA pages on science.nasa.gov). Reads bolumler/<kod>/elle_adaylar.json:

  [{"scenes": [1, 3], "url": "https://assets.science.nasa.gov/.../PIA26729.png", "title": "...",
    "credit_line": "NASA/JPL-Caltech/MSSS", "page": "https://science.nasa.gov/photojournal/...",
    "label": "Earth"|null, "license": "public domain (NASA)", "description": "..."}]

For every scene the image is downloaded once, a 960 px preview `aday_N.jpg` is written next to the other candidates and a
candidate (`full_url` = the full-size file) is appended to that scene's meta.json. Re-running is safe (same url = skipped).
Usage: python3 tools/kurul_ekle.py <kod>
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kurul  # noqa: E402


def main(kod):
    d = kurul.bolum(kod)
    items = json.load(open(os.path.join(d, "elle_adaylar.json"), encoding="utf-8"))
    cache = {}
    for it in items:
        url = it["url"]
        if url not in cache:
            fd, tmp = tempfile.mkstemp(suffix=os.path.splitext(url)[1] or ".jpg")
            os.close(fd)
            kurul.http_indir(url, tmp)
            cache[url] = tmp
        for sid in it["scenes"]:
            kl = os.path.join(d, "adaylar", f"scene_{int(sid):03d}")
            mp = os.path.join(kl, "meta.json")
            meta = json.load(open(mp, encoding="utf-8"))
            if any(c.get("full_url") == url for c in meta["candidates"]):
                continue
            idx = max([c["index"] for c in meta["candidates"]] + [-1]) + 1
            dest = os.path.join(kl, f"aday_{idx}.jpg")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", cache[url], "-frames:v", "1",
                            "-vf", "scale='min(960,iw)':-2", "-q:v", "3", dest], check=True)
            meta["candidates"].append({
                "index": idx, "file": os.path.relpath(dest, kurul.ROOT), "nasa_id": it.get("nasa_id") or os.path.basename(url),
                "title": it["title"], "center": it.get("center", "NASA"), "date": it.get("date", ""),
                "description": it.get("description", ""), "links": [url], "full_url": url, "media": "photo",
                "source": "science.nasa.gov (hand-added)", "credit_line": it["credit_line"], "page": it.get("page", ""),
                "label": it.get("label"), "license": it.get("license", "public domain (NASA)")})
            json.dump(meta, open(mp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
            print(f"EKLENDİ: sahne {sid} ← {it['title']} (aday {idx})")
    for t in cache.values():
        os.remove(t)


if __name__ == "__main__":
    main(sys.argv[1])
