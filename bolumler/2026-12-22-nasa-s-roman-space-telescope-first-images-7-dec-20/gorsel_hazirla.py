#!/usr/bin/env python3
"""Bu bölümün adaylarını ve assets/ dosyalarını ONAYLI sahne planındaki kaynaklardan üretir (NASA genel araması yok).
Kullanım (depo kökünden): python3 bolumler/<kod>/gorsel_hazirla.py adaylar | assets
Temiz kopyada tek komut: python3 bolumler/<kod>/gorsel_hazirla.py kur
Kaynak dosyalar bolumler/<kod>/kaynak/ altında (git'e girmez)."""
import glob, json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageEnhance, ImageOps
Image.MAX_IMAGE_PIXELS = None
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(D)); K = D + "/kaynak/"
sys.path.insert(0, ROOT + "/tools"); import kurul

ID = {"mw": "STScI-01M91239P2E7R443PXVB8R7Y3H", "car": "STScI-01M9127D0NP9VQR3GVYXKY7AYM", "ori": "STScI-01M912197P56F57W76FA1F75HH",
      "lmc": "STScI-01M912A0QA0JKBN3A99GAVHWZQ", "fnx": "STScI-01M90ZZTSTZEH4SZN6SVCJZVN4", "abl": "STScI-01M8YEM6DKGDVYNZAXYC0F3DBX",
      "beta": "Roman-Beta-Carina-Thumb"}
STD = "NASA, STScI, Caltech/IPAC"
KREDI = {**{k: STD for k in ID}, "abl": "NASA, Caltech/IPAC, STScI", "beta": "NASA, JPL, Caltech/IPAC, STScI"}
# (merkez x, merkez y, genişlik) — kaynağın oranı olarak; 16:9
KIRP = {"mw": [(.50,.27,.86),(.50,.50,.90),(.35,.17,.50),(.66,.30,.50),(.50,.42,.55),(.40,.62,.45),(.68,.20,.46),(.33,.40,.48),(.55,.80,.60),(.64,.55,.48)],
        "car": [(.50,.50,.78),(.45,.55,.46),(.28,.22,.40),(.68,.40,.42),(.22,.62,.34),(.70,.72,.36),(.46,.60,.30),(.38,.34,.44),(.60,.50,.55),(.33,.68,.36)],
        "ori": [(.53,.53,.62),(.52,.50,.40),(.55,.62,.45),(.58,.34,.42),(.50,.52,.30),(.62,.22,.38)],
        "lmc": [(.67,.69,.24),(.43,.69,.24),(.50,.52,.50),(.35,.45,.34)],
        "fnx": [(.46,.46,.42),(.39,.40,.26),(.50,.45,.62),(.82,.30,.24)],
        "abl": [(.48,.45,.40),(.50,.40,.26),(.34,.66,.36)],
        "beta": [(.50,.50,.80),(.50,.50,.60),(.50,.50,1.0)]}
SAHNE = {"mw": "1 2 3 4 6 8 9 10 11 12 14 46 48 51 69 70 71 78 79 81",
         "car": "13 17 18 19 25 33 35 39 47 56 57 59 62 63 68 76 80 85",
         "ori": "16 23 24 37 40 42 50 52 55 58 60 64 66 67 73 75 77 82",
         "lmc": "26 27 28 29", "fnx": "41 43 44 45", "abl": "32", "beta": "38"}
KAYNAK = {int(i): k for k, v in SAHNE.items() for i in v.split()}
TUR_URL = "https://assets.science.nasa.gov/content/dam/science/missions/rst/science/first-images/"
TUR = {"car": TUR_URL + "carina-nebula-complex/Carina%20Short%20HORIZ%201080%2010.mp4",
       "ori": TUR_URL + "orion-nebula/ORION%20Short%20HORIZ%201080%2010.mp4",
       "gc": TUR_URL + "galactic-center/GAL%20CEN%20Short%20HORIZ%201080%2010.mp4"}
# video sahneleri
MERCEK = {5: ("rogue", 0), 7: ("bh", 3), 61: ("bh", 5), 65: ("rogue", 6), 72: ("bh", 4), 84: ("rogue", 0)}  # (klip, mozaik kırpımı)
TURLU = {15: ("car", 5), 20: ("ori", 30), 22: ("car", 20), 34: ("car", 36), 53: ("gc", 20), 54: ("ori", 48)}
kaynaklar = {}
PLANK = json.load(open(D + "/kirpim_plani.json", encoding="utf-8")) if os.path.exists(D + "/kirpim_plani.json") else {}
for _s, _b in PLANK.get("tur_baslangic", {}).items():
    TURLU[int(_s)] = (TURLU[int(_s)][0], _b)


def kirp_sahne(anahtar, w=2560):
    """kirpim_plani.json'daki bölge; yoksa None."""
    r = PLANK.get("rect", {}).get(str(anahtar))
    if not r:
        return None
    k, cx, cy, f = r
    if k not in kaynaklar:
        kaynaklar[k] = Image.open(K + k + ".jpg").convert("RGB")
    im = kaynaklar[k]; cw = im.width * f; ch = cw * 9 / 16
    x = min(max(0, im.width * cx - cw / 2), im.width - cw); y = min(max(0, im.height * cy - ch / 2), im.height - ch)
    out = im.crop((round(x), round(y), round(x + cw), round(y + ch)))
    w = min(w, max(1920, out.width))
    out = out.resize((w, w * 9 // 16), Image.LANCZOS)
    if k in ("lmc", "fnx", "abl"):
        out = ImageEnhance.Contrast(ImageEnhance.Brightness(out).enhance(1.14)).enhance(1.05)
    return out


def kirp(k, i, w=2560):
    if k not in kaynaklar:
        kaynaklar[k] = Image.open(K + k + ".jpg").convert("RGB")
    im = kaynaklar[k]; cx, cy, f = KIRP[k][i % len(KIRP[k])]
    cw = im.width * f; ch = cw * 9 / 16
    if ch > im.height:
        ch = im.height; cw = ch * 16 / 9
    x = min(max(0, im.width * cx - cw / 2), im.width - cw); y = min(max(0, im.height * cy - ch / 2), im.height - ch)
    out = im.crop((round(x), round(y), round(x + cw), round(y + ch)))
    w = min(w, max(1920, out.width))
    out = out.resize((w, w * 9 // 16), Image.LANCZOS)
    if k in ("lmc", "fnx", "abl"):  # koyu kaynaklar: en fazla +%15 (bölüm D-2)
        out = ImageEnhance.Contrast(ImageEnhance.Brightness(out).enhance(1.14)).enhance(1.05)
    return out


def izgara(sira, bos=0):
    S = Image.new("RGB", (2560, 1440), (58, 78, 112)); n = len(sira) + bos
    for j, k in enumerate(sira + [None] * bos):
        satir = 0 if j < (n + 1) // 2 else 1
        adet = (n + 1) // 2 if satir == 0 else n - (n + 1) // 2
        sutun = j - satir * ((n + 1) // 2)
        w, h = 2560 // ((n + 1) // 2) - 30, 640
        x = (2560 - adet * (w + 30)) // 2 + 15 + sutun * (w + 30); y = 60 + satir * 680
        if k is None:
            ImageDraw.Draw(S).rectangle((x, y, x + w, y + h), outline=(98, 194, 207), width=8)
            continue
        src = Image.open(K + k + ".jpg").convert("RGB") if k != "beta" else Image.open(K + "beta.jpg").convert("RGB")
        S.paste(ImageOps.fit(kirp(k, 1 if k == "mw" else 0), (w, h), Image.LANCZOS), (x, y))
    return S


def ff(*a):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *a], check=True, capture_output=True, timeout=900)


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-an"]


def duragan(img, sure, hedef):
    p = K + "tmp_still.jpg"; img.save(p, quality=93)
    n = max(1, round(sure * 30))
    ff("-i", p, "-vf", f"zoompan=z='1+0.08*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps=30", "-frames:v", str(n), *ENC, hedef)


def birlestir(a, b, hedef):
    ff("-i", a, "-i", b, "-filter_complex", "[0:v]fps=30,setsar=1[a];[1:v]fps=30,setsar=1[b];[a][b]concat=n=2:v=1[v]", "-map", "[v]", *ENC, hedef)


def klip(sid, sure):
    L = min(25.0, sure * 1.6 + 1.5); out = f"{K}klip_{sid:03d}.mp4"
    if sid in MERCEK or sid == 49:
        a, b = K + "tmp_a.mp4", K + "tmp_b.mp4"
        if sid == 49:
            ad, bas, n, c, grade = "sim", 10.0, 4.5, 5, "null"
        else:
            ad, c = MERCEK[sid]; bas, n, grade = 4.5, 3.0, "eq=brightness=0.05:gamma=1.3:contrast=1.1"
            m = PLANK.get("mercek", {}).get(str(sid))
            if m:
                bas, grade = m["bas"], m["crop"] + "," + grade
        ff("-ss", str(bas), "-i", K + ad + ".mp4", "-t", str(n), "-vf", f"{grade},scale=1920:1080,fps=30", *ENC, a)
        duragan(kirp_sahne(sid) or kirp("mw", c), max(1.0, L - n), b); birlestir(a, b, out)
        nid = "Galactic_Bulge_Survey_SIM_14452" if sid == 49 else ("SVS-20315-RogueP" if ad == "rogue" else "SVS-20315-BH")
        kr = "NASA's Goddard Space Flight Center / Matthew Penny (LSU)" if sid == 49 else "NASA's Goddard Space Flight Center/CI Lab"
        return out, nid, f"{kr}; still: {STD}"
    bg = K + "tmp_bg.jpg"; (kirp_sahne(sid, 1920) or kirp("car", {30: 1, 83: 8, 36: 6}[sid], 1920)).resize((1920, 1080)).save(bg, quality=93)
    if sid == 36:
        src, ss, vf, nid = K + "cor.mp4", 0, "scale=900:900:flags=neighbor", "Coronagraph-CLIP"
        kr = "NASA, JPL, Caltech/IPAC, STScI; Image Processing: Garreth Ruane (JPL), Joon Seo (JPL)"
    else:
        src, ss, vf, nid = K + "lmc.mp4", 5, "crop=iw*0.42:ih*0.745:iw*0.52:ih*0.13,scale=900:900:flags=lanczos", "Roman-LMC-Variable-Star-Animation"
        kr = STD + "; Image Processing: Alyssa Pagan (STScI), Joseph DePasquale (STScI), Robert Hurt (Caltech/IPAC), Dario Fadda (STScI), Maxime Rizzo (NASA Goddard)"
    ff("-loop", "1", "-i", bg, "-ss", str(ss), "-i", src, "-filter_complex",
       f"[1:v]{vf},fps=30,pad=912:912:6:6:white,tpad=stop_mode=clone:stop_duration=30[p];[0:v]fps=30[b];[b][p]overlay=(W-w)/2:(H-h)/2[v]",
       "-map", "[v]", "-t", f"{L:.2f}", *ENC, out)
    return out, nid, kr


def adaylar():
    plan = kurul.oku_json(D + "/sahne_plani.json")["scenes"]; sayac = {}; video_sec = []
    shutil.rmtree(D + "/adaylar", ignore_errors=True); shutil.rmtree(D + "/secimler", ignore_errors=True); os.makedirs(D + "/secimler")
    for s in plan:
        sid = int(s["id"]); kl = f"{D}/adaylar/scene_{sid:03d}"; os.makedirs(kl); c = []
        def ekle(onizleme, nid, title, kredi, full, media="photo", **ek):
            i = len(c); p = f"{kl}/aday_{i}.jpg"
            onizleme.copy().convert("RGB").resize((960, 540), Image.LANCZOS).save(p, quality=88)
            c.append({"index": i, "file": os.path.relpath(p, ROOT), "nasa_id": nid, "title": title, "center": "NASA", "credit_line": kredi,
                      "full_url": full, "media": media, "source": "science.nasa.gov", "license": "public domain (NASA)", "links": [], **ek})
        sure = float(s["duration_s"])
        if sid in MERCEK or sid in (30, 36, 49, 83) or sid in TURLU:
            if sid in TURLU:
                k, bas = TURLU[sid]; url, nid, kr = TUR[k], f"Roman-tour-{k}", STD + "; Producer: Scott Wiessinger (NASA Goddard)"
                kare = K + "tmp_kare.jpg"; ff("-ss", str(bas + 1), "-i", K + {"car": "car_tur", "ori": "ori_tur", "gc": "gc_tur"}[k] + ".mp4", "-frames:v", "1", kare)
            else:
                url, nid, kr = klip(sid, sure); bas = 0
                kare = K + "tmp_kare.jpg"; ff("-ss", "1", "-i", url, "-frames:v", "1", kare)
            ekle(Image.open(kare), nid, s["visual_brief"][:100], kr, url, "video", video_url=url, duration_s=None, width=1920, height=1080)
            video_sec.append({"scene_id": sid, "chosen": 0, "focus_x": 0.5, "start_s": bas, "fit_score": 8, "reason": "Onaylı plandaki klip.", "issues": []})
        elif sid in (21, 74):
            sira = ["mw", "car", "ori", "lmc", "fnx", "abl", "beta"] if sid == 21 else ["car", "ori", "mw", "beta", "abl", "lmc", "fnx"]
            img = izgara(sira, 0 if sid == 21 else 2); p = f"{K}izgara_{sid}.jpg"; img.save(p, quality=93)
            ekle(img, f"Roman-seven-first-looks-{sid}", "Yedi ilk görüntü ızgarası", STD + "; Beta Carinae: NASA, JPL, Caltech/IPAC, STScI", p)
        elif sid == 31:
            kare = K + "tmp_kare.jpg"; ff("-ss", "9", "-i", K + "lmc.mp4", "-vf", "crop=iw*0.42:ih*0.745:iw*0.52:ih*0.13,scale=900:900", "-frames:v", "1", kare)
            img = kirp("car", 3); foto = ImageOps.expand(Image.open(kare).convert("RGB"), 36, "white"); img.paste(foto, ((img.width - foto.width) // 2, (img.height - foto.height) // 2))
            p = f"{K}donmus_31.jpg"; img.save(p, quality=93); ekle(img, ID["lmc"], "LMC karesi, baskı olarak donmuş", STD, p)
        else:
            k = KAYNAK[sid]; n = sayac.get(k, 0); sayac[k] = n + 1; m = len(KIRP[k])
            for j in range(min(3, m)):
                v = (n + j * 3) % m if m > 3 else (n + j) % m
                img = kirp(k, v); p = f"{K}kirp_{k}_{v}.jpg"
                if not os.path.exists(p): img.save(p, quality=93)
                ekle(img, f"{ID[k]}#c{v}", f"Roman {k} kırpım {v}", KREDI[k], p)
        kurul.yaz(f"{kl}/meta.json", {"scene_id": sid, "media": "video" if c[0]["media"] == "video" else "photo", "scene_duration_s": sure,
                  "narration": s.get("narration", ""), "visual_brief": s.get("visual_brief", ""), "purpose": s.get("purpose", ""), "nasa_query": "", "candidates": c})
    kurul.yaz(D + "/secimler/video.json", {"selections": video_sec})
    foto = [int(s["id"]) for s in plan if int(s["id"]) not in {v["scene_id"] for v in video_sec}]
    for g in range(0, len(foto), 12):
        print(f"GRUP {g // 12 + 1}: {','.join(map(str, foto[g:g + 12]))}")


def assets():
    plan = {int(s["id"]): s for s in kurul.oku_json(D + "/sahne_plani.json")["scenes"]}
    sec = kurul.secimleri_oku(D); os.makedirs(D + "/assets", exist_ok=True); hata = []
    for sid, s in plan.items():
        m = kurul.oku_json(f"{D}/adaylar/scene_{sid:03d}/meta.json"); x = sec.get(sid)
        if not x or int(x.get("chosen", -1)) < 0:
            x = {"scene_id": sid, "chosen": 0}; hata.append(sid)
        c = next(a for a in m["candidates"] if a["index"] == int(x["chosen"]))
        if c["media"] == "video":
            L = min(25.0, float(s["duration_s"]) * 1.6 + 1.5)
            if not kurul.video_kes(c, f"{D}/assets/scene_{sid:03d}.mp4", float(x.get("start_s") or 0), L):
                hata.append(sid)
            if sid in PLANK.get("ters", []):
                v = f"{D}/assets/scene_{sid:03d}.mp4"; kes = min(float(s["duration_s"]) + 1.0, L)
                ff("-t", f"{kes:.2f}", "-i", v, "-vf", "reverse", *ENC, K + "ters.mp4"); shutil.copy(K + "ters.mp4", v)
        else:
            hedef = f"{D}/assets/scene_{sid:03d}.jpg"; img = kirp_sahne(sid)
            if img is None:
                shutil.copy(c["full_url"], hedef)
            elif sid == 31:
                ff("-ss", "9", "-i", K + "lmc.mp4", "-vf", "crop=iw*0.42:ih*0.745:iw*0.52:ih*0.13,scale=760:760", "-frames:v", "1", K + "tmp_kare.jpg")
                foto = ImageOps.expand(Image.open(K + "tmp_kare.jpg").convert("RGB"), 36, "white")
                img.paste(foto, ((img.width - foto.width) // 2, (img.height - foto.height) // 2)); img.save(hedef, quality=93)
            else:
                img.save(hedef, quality=93)
    for p in glob.glob(D + "/adaylar/scene_*/meta.json"):  # kredi listesi kırpım başına değil, görüntü başına
        m = kurul.oku_json(p)
        for c in m["candidates"]:
            c["nasa_id"] = c["nasa_id"].split("#")[0]
        kurul.yaz(p, m)
    print("ASSETS:", len(glob.glob(D + "/assets/scene_*")), "| sorunlu:", hata)


R = "https://assets.science.nasa.gov/content/dam/science/missions/rst/releases/2026/12/"
SVS = "https://assets.science.nasa.gov/content/dam/science/cds/svs/"
FI = TUR_URL
INDIR = {"mwb.jpg": R + ID["mw"] + ".jpg/jcr:content/renditions/12.5-.jpeg",
         **{k + ".jpg": R + ID[k] + ".jpg" for k in ("mw", "car", "ori", "lmc", "fnx", "abl")},
         "beta.jpg": FI + "beta-carinae/Roman-Beta-Carina-Thumb.jpg",
         "car_tur.mp4": TUR["car"], "ori_tur.mp4": TUR["ori"], "gc_tur.mp4": TUR["gc"],
         "lmc.mp4": FI + "lmc-bar/Roman%20LMC%20Variable%20Star%20Animation.mp4", "cor.mp4": FI + "beta-carinae/Coronagraph%20CLIP.mp4",
         "sim.mp4": SVS + "a010000/a014400/a014452/Simulated_GBS_Image_Tiled_1080.mp4",
         "rogue.mp4": SVS + "a020000/a020300/a020315/ROMAN_MicroL_RogueP_4k_30fps_h264.mp4",
         "bh.mp4": SVS + "a020000/a020300/a020315/Microlensing_BH_4k_30fps_h264.mp4"}
EK = ((4, 5), (71, 5), (78, 0), (9, 2))  # (sahne, mozaik kırpımı): secimler/z_duzeltme.json'un kullandığı adaylar


def ek_aday(sid, v):
    mp = f"{D}/adaylar/scene_{sid:03d}/meta.json"; m = kurul.oku_json(mp)
    if any(c["nasa_id"].endswith(f"#c{v}") for c in m["candidates"]):
        return
    p = f"{K}kirp_mw_{v}.jpg"; img = kirp("mw", v); img.save(p, quality=93)
    i = len(m["candidates"]); f = f"{D}/adaylar/scene_{sid:03d}/aday_{i}.jpg"; img.resize((960, 540)).save(f, quality=88)
    c = dict(m["candidates"][0]); c.update(index=i, file=os.path.relpath(f, ROOT), nasa_id=ID["mw"] + f"#c{v}", title=f"Roman mw kırpım {v}", full_url=p)
    m["candidates"].append(c); kurul.yaz(mp, m)


def kur():
    """Temiz kopyada assets/ klasörünü baştan kurar: kaynakları indirir, adayları üretir, kayıtlı seçimleri korur, klipleri çizer."""
    os.makedirs(K, exist_ok=True)
    for ad, url in INDIR.items():
        if not os.path.exists(K + ad):
            print("indiriliyor", ad); subprocess.run(["curl", "-sSfL", "-o", K + ad + ".part", url], check=True); os.replace(K + ad + ".part", K + ad)
    secim = {p: open(p, encoding="utf-8").read() for p in glob.glob(D + "/secimler/*.json")}
    adaylar()
    for p, t in secim.items():
        open(p, "w", encoding="utf-8").write(t)
    for sid, v in EK:
        ek_aday(sid, v)
    assets()
    subprocess.run([sys.executable, D + "/grafik_sahneleri.py"], check=True)


if __name__ == "__main__":
    {"adaylar": adaylar, "assets": assets, "kur": kur}[sys.argv[1]]()

# 05:55-06:55 ara görüntüleri (etiketler.json "inserts"): gerçek NASA mozaiklerinin kullanılmamış bölgeleri
for _ad, _k, _cx, _cy, _w in (("ara_a", "car", .24, .166, .3), ("ara_b", "lmc", .76, .663, .26), ("ara_c", "ori", .54, .681, .3)):
    _im = __import__("PIL.Image").Image.open(f"{__import__('os').path.dirname(__import__('os').path.abspath(__file__))}/kaynak/{_k}.jpg").convert("RGB")
    _cw = _im.width * _w; _ch = _cw * 9 / 16
    _im.crop((int(_im.width * _cx - _cw / 2), int(_im.height * _cy - _ch / 2), int(_im.width * _cx + _cw / 2), int(_im.height * _cy + _ch / 2))).resize((2304, 1296), 1).save(f"{__import__('os').path.dirname(__import__('os').path.abspath(__file__))}/assets/{_ad}.jpg", quality=92)
