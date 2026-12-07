#!/usr/bin/env python3
"""Apply bolumler/<kod>/kirpmalar.json: write 16:9 crops of a wide source picture over assets/scene_NNN.jpg
(run after `kurul.py indir`, before `kurul.py paketle`). Usage: python3 tools/kurul_kirp.py <kod>"""
import json, os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
kod = sys.argv[1]
d = os.path.join("bolumler", kod)
cfg = json.load(open(os.path.join(d, "kirpmalar.json"), encoding="utf-8"))
src = Image.open(os.path.join(d, cfg["source"])).convert("RGB")
for sid, (x, y, w, h) in cfg["crops"].items():
    out = os.path.join(d, "assets", f"scene_{int(sid):03d}.jpg")
    src.crop((x, y, x + w, y + h)).save(out, quality=92)
    for ext in (".png",):
        p = out[:-4] + ext
        if os.path.exists(p):
            os.remove(p)
    print(f"KIRPMA: sahne {sid} ← {cfg['source']} [{x},{y},{w},{h}]")
