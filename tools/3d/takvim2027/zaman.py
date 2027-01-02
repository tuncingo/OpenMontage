"""Gerçek anlatım sürelerinden bölüm zaman çizelgesi. zaman.py <kod> <çalışma klasörü> [--plan: sahne_plani.json sürelerini de güncelle]
Yazar: <klasör>/bolum.json (sahneler: kare aralığı, etiket, kaynak, ekran yazıları, altyazı satırları)."""
import json, os, re, sys
import soundfile as sf
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
KOD, W = sys.argv[1:3]; D = f"{ROOT}/bolumler/{KOD}"; A = f"{ROOT}/projects/{KOD}/assets/audio/scenes/scene_%03d"
BURA = os.path.dirname(os.path.abspath(__file__))
ILK, KES1, SON = 4.2, 5.4, 3.0  # anlatımın başı, ilk kesme, sondaki sessiz bekleme (sn)
plan = json.load(open(f"{D}/sahne_plani.json")); G = json.load(open(f"{D}/grafik.json")); V = json.load(open(f"{BURA}/sahneler.json"))
def satirlar(metin, a, b, en=56):
    """Cümleyi en fazla `en` harflik altyazı satırlarına böl; süre harf sayısıyla orantılı."""
    w = metin.split(); n = -(-len(metin) // en); BAG = set("a an the of to in on by and or but are is was will that this its their your from with for than about only most may not as at be it you we so".split())
    while True:  # en dengeli bölme: noktalama sonrası tercih, bağlaçta bitme ve tek kelimelik satır cezalı
        en_iyi = {0: (0.0, [])}; hedef = len(metin) / n
        for _ in range(n):
            yeni = {}
            for i, (ceza, L) in en_iyi.items():
                for j in range(i + 1, len(w) + 1):
                    x = " ".join(w[i:j])
                    if len(x) > en: break
                    c = ((len(x) - hedef) / hedef) ** 2 + (0 if j == len(w) or w[j - 1][-1] in ",:;" else .25) + (.6 if j < len(w) and w[j - 1].lower() in BAG else 0) + (.5 if j - i == 1 and len(w) > 2 else 0)
                    if j not in yeni or ceza + c < yeni[j][0]: yeni[j] = (ceza + c, L + [x])
            en_iyi = yeni
        if len(w) in en_iyi: L = en_iyi[len(w)][1]; break
        n += 1
    top = sum(len(x) + 2 for x in L); t = a; out = []
    for x in L: e = t + (b - a) * (len(x) + 2) / top; out.append([round(t, 3), round(e, 3), x]); t = e
    return out
t = ILK; R = []; sinir = []
for s in plan["scenes"]:
    sid = s["id"]
    if s["narration"]:
        d = sf.info(A % sid + ".wav").duration; seg = json.load(open(A % sid + ".json"))["segments"]
        sub = [q for x in seg for q in satirlar(x["text"], t + x["start"], t + x["end"])]; bas = t; t += d
    else: d, sub, bas = ILK, V.get(str(sid), {}).get("telsiz", []), 0.0
    R.append([s, bas, sub])
toplam = t + SON
bas = [0.0, KES1] + [x[1] for x in R[2:]] + [toplam]
FPS = 30; out = []; ov = {}
for o in G["overlays"]: ov.setdefault(o["scene_id"], []).append(o)
iz = {x["scene_id"]: x for x in G["evidence_tracker"]}
for i, (s, b, sub) in enumerate(R):
    sid = s["id"]; f0, f1 = round(bas[i] * FPS), round(bas[i + 1] * FPS); d = (f1 - f0) / FPS; v = V.get(str(sid), {})
    eski = V["_plan_sureleri"].get(str(sid)) or s["duration_s"]; k = d / eski
    yz = [] if v.get("yazi") == [] else [dict(t=o["text"], p=o["position"], s=o["style"], m=o.get("stamp"), a=0 if o["in_s"] <= .25 else round(o["in_s"] * k, 2), b=99 if o["out_s"] >= eski - .9 else round(o["out_s"] * k, 2)) for o in ov.get(sid, [])]
    out.append(dict(id=sid, f0=f0, f1=f1, d=round(d, 3), yazi=v.get("yazi", yz), sub=sub, iz=iz.get(sid), **{k2: x for k2, x in v.items() if k2 != "yazi"}))
    if "--plan" in sys.argv: s["start_s"] = round(bas[i], 2); s["duration_s"] = round(d, 2)
altlar = [q for x in R for q in x[2]]
json.dump(dict(fps=FPS, toplam_kare=out[-1]["f1"], anlatim_basi=ILK, sahneler=out, altyazi=altlar), open(f"{W}/bolum.json", "w"), ensure_ascii=False)
if "--plan" in sys.argv:
    plan["total_duration_s"] = round(toplam, 1); json.dump(plan, open(f"{D}/sahne_plani.json", "w"), ensure_ascii=False, indent=2)
    zz = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x // 60 % 60, x % 60, round(x % 1 * 1000) % 1000)
    open(f"{D}/altyazi_en.srt", "w").write("\n".join(f"{i}\n{zz(a)} --> {zz(b)}\n{x}\n" for i, (a, b, x) in enumerate(altlar, 1)))
vaat = next(b for s, b, _ in R if s["id"] == 104)
print(f"toplam {toplam:.1f} sn ({int(toplam//60)}:{toplam%60:04.1f}) · {len(out)} sahne · vaat cümlesi {vaat:.2f}. sn · {out[-1]['f1']} kare")
for x in out:
    if x["d"] > 8: print("  8 sn üstü:", x["id"], x["d"], x.get("cekim") and len(x["cekim"]))
