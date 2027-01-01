"""Plan, kredi ve yayın paketini videoda gerçekten kullanılanlarla eşitle. esitle.py <kod>"""
import json, os, subprocess, sys
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); K = sys.argv[1]; D = f"{R}/bolumler/{K}"
V = json.load(open(f"{R}/tools/3d/takvim2027/sahneler.json")); P = json.load(open(f"{D}/sahne_plani.json"))
kos = lambda *a: subprocess.run([sys.executable, f"{R}/tools/kurul.py", *a, K], cwd=R, check=True, capture_output=True, text=True).stdout
for s in P["scenes"]:
    v = V[str(s["id"])]; s["etiket"] = v["etiket"]; s["kaynak_ekran"] = v["kaynak"]
    if s["id"] in (47, 67): s["uc_boyut"] = True; s["media"] = "video"; s["lisans"] = "kendi; NASA dokusu"
    if s["id"] in (6, 29, 40, 41): s["media"] = "video"
json.dump(P, open(f"{D}/sahne_plani.json", "w"), ensure_ascii=False, indent=2)
print(kos("paketle")[-700:])
EK = {6: "KSC_12282026_Artemis III_Short Stack_Rollout", 40: "KSC_12282026_Artemis III_Short Stack_Rollout; SLS_KSC_12282026_Artemis III Short Stack Rollout to Pad 39b broll", 41: "KSC-20261228-MH-JLS01-Artemis_III_Short_Stack_Rollout_VAB_To_LC39B-WON-M28755_1", 29: "jsc2022m000172_Earth_in_4K_Expedition_65_Edition"}
p = json.load(open(f"{D}/production.json"))
for s in p["scenes"]:
    if s["id"] in EK: s["image"] = None; s["media"] = "video"; s["video"] = {"source": "nasa", "nasa_id": EK[s["id"]], "credit": "NASA — " + EK[s["id"]], "file": "tools/3d/takvim2027/hazirla.py (ek klipler)"}
    if s["id"] in (47, 67): s["image"] = s["video"] = None
json.dump(p, open(f"{D}/production.json", "w"), ensure_ascii=False, indent=2)
L = [x for x in open(f"{D}/credits.txt").read().splitlines() if " — " in x and not any(y in x for y in ("Short Stack Rollout_2", "Short Stack Rollout_3", "KSC-04012026", "iss071e439624", "rotating_mars", "GSFC_20171208_Archive_e002131"))]
L += ["NASA/KSC — KSC_12282026_Artemis III_Short Stack_Rollout", "NASA/MSFC — SLS_KSC_12282026_Artemis III Short Stack Rollout to Pad 39b (timelapse and b-roll)", "NASA/KSC — " + EK[41], "NASA/JSC — " + EK[29],
  "3D textures: NASA Earth Observatory (Blue Marble) — land_shallow_topo", "3D textures: NASA's Scientific Visualization Studio (CGI Moon Kit, LRO) — svs.gsfc.nasa.gov/4720", "3D textures: NASA/JPL/Space Science Institute — PIA07782 (Jupiter, Cassini)", "3D textures: NASA 3D Resources — Mars", "3D textures: NASA/Johns Hopkins APL/Carnegie Institution of Washington — MESSENGER enhanced-colour Mercury map", "Jupiter map in Jupiter01: NASA, ESA (Hubble); animation NASA's Goddard Space Flight Center Scientific Visualization Studio", "3D background: NASA/JPL-Caltech — PIA13932 (Spitzer, galactic centre)", "3D data: NASA/JPL — DE421 ephemeris (Sun and Moon positions); ESA NEOCC (asteroid 1999 AN10)"]
open(f"{D}/credits.txt", "w").write("Image & video credits:\n" + "\n".join(sorted(set(L))) + "\n\nMusic: Sir Cubworth - The Long Voyage to Outer Space (YouTube Audio Library)\n")
st = json.load(open(f"{D}/strateji.json")); B = {s["id"]: s["start_s"] for s in P["scenes"]}; z = lambda i: "%02d:%02d" % divmod(int(B[i]), 60)
bol = [(101, "What is fixed in 2027, and what is not"), (12, "Roman's planet hunt"), (16, "February: Jupiter, Mars and two eclipses"), (25, "Quick round: Hera, Plato, Haven-1, Starship"), (30, "BepiColombo at Mercury"), (37, "Artemis III"), (44, "The August 2 total solar eclipse"), (51, "Asteroid 1999 AN10 passes Earth"), (59, "Lucy visits the Trojan asteroids"), (67, "Missions bound for Mars"), (72, "Your 2027, and the one date that will not move")]
d = st["description"]; a, b = d.index("CHAPTERS"), d.index("SOURCES"); d = d[:a] + "CHAPTERS\n" + "\n".join(f"{z(i)} {t}" for i, t in bol) + "\n\n" + d[b:]
d = d.replace("It will not be total anywhere in the US.", "It will not be total anywhere in the US: NASA names only northern Maine, for a partial eclipse.") if "northern Maine" not in d else d
i = d.find("\nCREDITS"); d = d[:i].rstrip() if i > 0 else d
st["description"] = d; st["chapters"] = [{"time": z(i), "title": t} for i, t in bol]; json.dump(st, open(f"{D}/strateji.json", "w"), ensure_ascii=False, indent=2)
print(kos("yayin")[-500:])
y = open(f"{D}/yayin_paketi.md").read(); im = '**YouTube "değiştirilmiş veya sentetik içerik" sorusu: Evet**'; assert im in y
y = y.replace(im + " (kendi 3B sahnemiz gerçekçi görünüyorsa; kanal/ogrenilenler.md F-b).", im + "\nGerekçe: 44 sahnenin tamamı ve 3 sahnenin (24, 34, 40) bir bölümü kendi 3B canlandırmamız (NASA/ESA verisi), anlatım yapay ses (Kokoro). Yapay zekâ görseli yok; gerçek görüntülerde yalnızca kırpma, hız ve en fazla %15 parlaklık ayarı var; sahne 64 ve 66 ara kare üretilerek yavaşlatıldı. Her 3B sahnede \"3D VISUALIZATION\" etiketi var.\n", 1)
open(f"{D}/yayin_paketi.md", "w").write(y)
