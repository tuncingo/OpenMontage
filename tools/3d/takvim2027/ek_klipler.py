"""Bölümün ek malzemesi: dokular, Artemis III / ISS klipleri, bütün kliplerin kareleri. ek_klipler.py <kod> <çalışma klasörü>
Önce: kurul.py indir <kod> ve hazirla.py. Yazar: <klasör>/{moon,mars,jupiter,merkur,merkez}.jpg, <klasör>/f/<klip>/%04d.jpg"""
import glob, io, json, os, shutil, subprocess, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); K, W = sys.argv[1:3]; A = f"{ROOT}/bolumler/{K}/assets"; os.makedirs(f"{W}/f", exist_ok=True)
q = lambda u: urllib.parse.quote(u.replace("http:", "https:"), safe=":/~"); al = lambda u: urllib.request.urlopen(q(u), timeout=180).read()
varlik = lambda n: [x["href"] for x in json.loads(urllib.request.urlopen("https://images-api.nasa.gov/asset/" + urllib.parse.quote(n)).read())["collection"]["items"]]
N = "https://assets.science.nasa.gov/content/dam/science/cds/"
def doku(ad, u, b): Image.open(io.BytesIO(al(u))).convert("RGB").resize(b, Image.LANCZOS).save(f"{W}/{ad}.jpg", quality=93)
doku("moon", N + "svs/a000000/a004700/a004720/lroc_color_poles_4k.tif", (4096, 2048)); doku("mars", N + "3d/resources/image/mars/Mars.tif", (1440, 720))
doku("jupiter", "https://images-assets.nasa.gov/image/PIA07782/PIA07782~orig.jpg", (3600, 1800))
doku("merkez", next(x for x in varlik("PIA13932") if "~large" in x or "~orig" in x), (4800, 2700))
Image.open(f"{A}/scene_034.jpg").convert("RGB").resize((4096, 2048), Image.LANCZOS).save(f"{W}/merkur.jpg", quality=93)
T = "KSC_12282026_Artemis III_Short Stack_Rollout"; R = "SLS_KSC_12282026_Artemis III Short Stack Rollout to Pad 39b"
EK = [("a3_6", T, 512, 9), ("a3_40a", T, 193, 9), ("a3_40b", R + " broll", 452, 9), ("a3_41", "KSC-20261228-MH-JLS01-Artemis_III_Short_Stack_Rollout_VAB_To_LC39B-WON-M28755_1", 62, 11), ("a3_36", R, 100, 12), ("iss_a", "jsc2022m000172_Earth_in_4K_Expedition_65_Edition", 820, 9)]
def kare(ad, src, on=(), vf="fps=30"): os.makedirs(f"{W}/f/{ad}", exist_ok=True); subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, on), "-i", src, "-an", "-vf", vf, "-q:v", "2", f"{W}/f/{ad}/%04d.jpg"], check=True)
def ek(x): n, kimlik, ss, t = x; kare(n, q(next(u for u in varlik(kimlik) if u.endswith("~large.mp4"))), ("-ss", ss, "-t", t), "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30")
with ThreadPoolExecutor(4) as e: list(e.map(ek, EK)); list(e.map(lambda f: kare(os.path.basename(f)[:-4], f), [f for f in glob.glob(f"{A}/scene_*.mp4") if "scene_10" not in f or "scene_010" in f]))
yv = "minterpolate=fps=60:mi_mode=mci,setpts=%s*PTS,fps=30"; kare("y64", f"{A}/scene_064.mp4", ("-ss", 2.6, "-t", 4.5), yv % 1.9); kare("y66", f"{A}/scene_066.mp4", ("-ss", 1.8, "-t", 1.6), yv % 2.1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2.87", "-i", f"{A}/scene_066.mp4", "-frames:v", "1", "-q:v", "1", f"{W}/f/dink.jpg"], check=True)
for i in ("024", "034", "056", "057"): im = Image.open(f"{A}/scene_{i}.jpg").convert("RGB"); im.thumbnail((3840, 3840)); im.save(f"{W}/f/scene_{i}.jpg", quality=94)
