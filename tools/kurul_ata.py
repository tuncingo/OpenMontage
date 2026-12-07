#!/usr/bin/env python3
"""Apply bolumler/<kod>/atama.json (scene -> nasa_id or [nasa_id, start_s]) to secimler/grup_1.json.
A candidate that is not yet in the scene's meta.json is copied there (from any other scene) with its preview.
Prints every id used more than once. Usage: python3 tools/kurul_ata.py <kod>"""
import collections, json, shutil, sys, os
kod = sys.argv[1]
d = os.path.join("bolumler", kod) + "/"
A = json.load(open(d + "atama.json"))
plan = json.load(open(d + "sahne_plani.json"))["scenes"]
pool = {}
for s in plan:
    for c in json.load(open(d + f"adaylar/scene_{s['id']:03d}/meta.json"))["candidates"]:
        pool.setdefault(c["nasa_id"], c)
def find(k):
    if k in pool: return pool[k]
    r = [v for n, v in pool.items() if n.startswith(k)]
    return r[0] if r else None
sel, cnt, miss = [], collections.Counter(), []
for s in plan:
    i = s["id"]; v = A[str(i)]; start = None
    if isinstance(v, list): v, start = v
    c = find(v)
    if not c: miss.append((i, v)); continue
    nid = c["nasa_id"]
    cnt['_'.join(nid.split('_')[:2]) if nid.startswith('msl') else nid.split('_')[0]] += 1
    mp = d + f"adaylar/scene_{i:03d}/meta.json"; m = json.load(open(mp))
    ex = next((x for x in m["candidates"] if x["nasa_id"] == nid), None)
    if not ex:
        n = max(int(x["index"]) for x in m["candidates"]) + 1
        ex = dict(c); ex["index"] = n
        dst = d + f"adaylar/scene_{i:03d}/aday_{n}.jpg"; shutil.copy(c["file"], dst); ex["file"] = dst
        m["candidates"].append(ex); json.dump(m, open(mp, "w"), indent=2, ensure_ascii=False)
    e = {"scene_id": i, "chosen": int(ex["index"]), "focus_x": 0.5, "fit_score": 7,
         "reason": "Revizyon ataması (atama.json)", "issues": [], "note": nid}
    if start is not None: e["start_s"] = start
    sel.append(e)
json.dump({"selections": sel}, open(d + "secimler/grup_1.json", "w"), indent=1, ensure_ascii=False)
print("eksik:", miss, "| 2+ kez kullanılan:", {k: v for k, v in cnt.items() if v > 1})
