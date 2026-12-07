#!/usr/bin/env python3
"""Split long scenes into two beats (two pictures) and renumber every per-scene artefact of the episode.

Input:  bolumler/<kod>/bolme.json   {"splits": {"<old id>": "<substring where part 2 starts>"}}
Changes (all consistently, old ids -> new ids): sahne_plani.json, adaylar/scene_XXX (dirs + meta.json), secimler/*.json
(rewritten as secimler/grup_1.json), grafik.json (overlays + evidence tracker), elle_adaylar.json (scene lists).
Part 2 gets a copy of part 1's candidates (same candidate indexes), `evidence_update` false, and is marked `"beat_of": <old id>`.
Writes bolumler/<kod>/bolme_haritasi.json (old id -> new ids). Usage: python3 tools/kurul_boles.py <kod>   (run ONCE)
"""
import glob, json, os, re, shutil, sys

kod = sys.argv[1]
d = os.path.join("bolumler", kod)
J = lambda p: json.load(open(os.path.join(d, p), encoding="utf-8"))


def W(p, o):
    json.dump(o, open(os.path.join(d, p), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


if os.path.exists(os.path.join(d, "bolme_haritasi.json")):
    sys.exit("bolme_haritasi.json var: bölme zaten uygulanmış")
cfg = J("bolme.json")["splits"]
plan = J("sahne_plani.json")
new_scenes, mapping, nid = [], {}, 1
for s in plan["scenes"]:
    old = int(s["id"])
    parts = [s]
    if str(old) in cfg:
        t = s["narration"]
        i = t.index(cfg[str(old)])
        a, b = t[:i].strip(), t[i:].strip()
        la, lb = len(a), len(b)
        da = round(s["duration_s"] * la / (la + lb), 1)
        sa, sb = dict(s), dict(s)
        sa["narration"], sa["duration_s"] = a, da
        sb["narration"], sb["duration_s"] = b, round(s["duration_s"] - da, 1)
        sb["evidence_update"] = False
        sb["beat_of"] = old
        sa["beat_of"] = old
        parts = [sa, sb]
    mapping[old] = []
    for p in parts:
        p = dict(p)
        p["id"] = nid
        p["old_id"] = old
        mapping[old].append(nid)
        new_scenes.append(p)
        nid += 1
plan["scenes"] = new_scenes
W("sahne_plani.json", plan)

# adaylar
src = os.path.join(d, "adaylar")
tmp = os.path.join(d, "adaylar_yeni")
shutil.rmtree(tmp, ignore_errors=True)
os.makedirs(tmp)
by_new = {s["id"]: s for s in new_scenes}
for old, news in mapping.items():
    for n in news:
        sd = os.path.join(src, f"scene_{old:03d}")
        dd = os.path.join(tmp, f"scene_{n:03d}")
        shutil.copytree(sd, dd)
        m = json.load(open(os.path.join(dd, "meta.json"), encoding="utf-8"))
        m["scene_id"] = n
        m["narration"] = by_new[n]["narration"]
        m["scene_duration_s"] = by_new[n]["duration_s"]
        for c in m["candidates"]:
            c["file"] = c["file"].replace(f"adaylar/scene_{old:03d}/", f"adaylar/scene_{n:03d}/")
        json.dump(m, open(os.path.join(dd, "meta.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
shutil.rmtree(src)
os.rename(tmp, src)

# secimler
sel = {}
for f in sorted(glob.glob(os.path.join(d, "secimler", "grup_*.json"))):
    for s in json.load(open(f, encoding="utf-8"))["selections"]:
        sel[int(s["scene_id"])] = s
    os.remove(f)
out = []
for old, news in mapping.items():
    for n in news:
        s = dict(sel[old])
        s["scene_id"] = n
        out.append(s)
W("secimler/grup_1.json", {"selections": out})

# grafik
g = J("grafik.json")
for o in g["overlays"]:
    old = int(o["scene_id"])
    news = mapping[old]
    k = 0
    if len(news) == 2 and by_new[news[1]]["narration"].split()[0:4] and o.get("part") == 2:
        k = 1
    o["scene_id"] = news[k]
for t in g["evidence_tracker"]:
    t["scene_id"] = mapping[int(t["scene_id"])][0]
W("grafik.json", g)

# elle_adaylar
e = J("elle_adaylar.json")
for it in e:
    it["scenes"] = [n for o in it["scenes"] for n in mapping[int(o)]]
W("elle_adaylar.json", e)
W("bolme_haritasi.json", {str(k): v for k, v in mapping.items()})
print("BÖLME:", {k: v for k, v in mapping.items() if len(v) > 1}, "→", nid - 1, "sahne")
