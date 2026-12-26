#!/usr/bin/env python3
"""Rebel Minds: Cosmos — dikey Short render'ı (1080x1920).

Girdi : bolumler/<kod>/shorts_plani.json  (youtube-stratejisti)   +  production.json  +  projects/<kod>/assets/audio/scenes/*.wav
Çıktı : bolumler/<kod>/shorts/short_<n>.mp4   (shorts/ .gitignore'da)

Her Short için:
  1. tools/kurul_render_props.py ile ilgili sahne aralığı için props üretilir (anlatı -14 LUFS, müzik ~-20 dB altında,
     başta/sonda yumuşak geçiş — bölümle aynı kurallar, Short için kısa fade)
  2. altyazılar bölümün subtitles_en.srt dosyasından (yoksa sahne metninden) alınır, güvenli alana sığacak şekilde
     en çok 2 satıra bölünür (satır başına ≤ 20 karakter)
  3. Remotion `RebelShort` kompozisyonu, 1080x1920 dikey olarak doğrudan sahnelerin assets/ görsel ve kliplerinden
     render edilir (cover + odak noktasını izleyen yatay pan; bulanık bant/16:9 kutu yok). Kurallar: kanal/stil_rehberi.md → "Shorts"

Kullanım: python tools/kurul_shorts.py <kod> [--only N] [--props-only] [--concurrency 2] [--narration-file final.mp4]
Proje .venv'i ile çalıştır (numpy + soundfile gerekir). Chromium yolu gerekirse REMOTION_BROWSER_EXECUTABLE ile verilir.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.environ.get("KURUL_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(os.path.abspath(__file__))
REMOTION = os.path.join(os.path.dirname(TOOLS), "remotion-composer")
MAX_CHARS = 20          # altyazı satırı başına en çok karakter (güvenli alan: 720 px genişlik, 50 px punto)
MAX_LINES = 2
MIN_CUE_S = 0.8
SHORT_FADE_IN, SHORT_FADE_OUT = 0.4, 1.5


def oku(path, varsayilan=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        if varsayilan is not None:
            return varsayilan
        sys.exit(f"HATA: dosya yok: {path}")


def srt_oku(path):
    """[(başlangıç sn, bitiş sn, metin)]"""
    try:
        with open(path, encoding="utf-8-sig") as f:
            txt = f.read()
    except FileNotFoundError:
        return []
    cues = []
    for blok in re.split(r"\n\s*\n", txt.replace("\r\n", "\n")):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", blok)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        t0 = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        t1 = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        satirlar = blok.strip().split("\n")
        i = next(k for k, l in enumerate(satirlar) if "-->" in l)
        metin = " ".join(satirlar[i + 1:]).strip()
        if metin:
            cues.append((t0, t1, metin))
    return cues


def satirlara_bol(kelimeler):
    """Kelimeleri açgözlü biçimde ≤MAX_CHARS'lık satırlara dizer. (satırlar, kalan kelimeler) döner; en çok MAX_LINES satır."""
    satirlar, mevcut, i = [], "", 0
    while i < len(kelimeler):
        k = kelimeler[i]
        aday = (mevcut + " " + k).strip()
        if len(aday) <= MAX_CHARS or not mevcut:
            mevcut = aday
            i += 1
        else:
            satirlar.append(mevcut)
            mevcut = ""
            if len(satirlar) == MAX_LINES:
                break
    if mevcut and len(satirlar) < MAX_LINES:
        satirlar.append(mevcut)
    return satirlar, kelimeler[i:]


def parcala(metin):
    """Metni her biri en çok 2 satırlık parçalara böler (satırlar '\\n' ile)."""
    kelimeler = metin.split()
    parcalar = []
    while kelimeler:
        satirlar, kelimeler = satirlara_bol(kelimeler)
        parcalar.append("\n".join(satirlar))
    return parcalar


def altyazilar(cues, toplam):
    """[(t0, t1, metin)] → parçalanmış, zamanı orantılı dağıtılmış altyazılar (en çok 2 satır)."""
    out = []
    for t0, t1, metin in cues:
        t0, t1 = max(0.0, t0), min(toplam, t1)
        if t1 - t0 < 0.2:
            continue
        pr = parcala(metin)
        agirlik = [max(1, len(p.replace("\n", " "))) for p in pr]
        toplam_a = sum(agirlik)
        t = t0
        for p, a in zip(pr, agirlik):
            d = (t1 - t0) * a / toplam_a
            out.append({"from_s": round(t, 3), "to_s": round(t + d, 3), "text": p})
            t += d
    return out


def gorsel_adimlari_uygula(props, sh, kod, ek):
    """shorts_plani.json -> `visual_beats`: bir sahnenin görseli anlatı sürerken her ~3-4.5 sn'de değişir (Ken Burns + çapraz geçiş).
    Biçim: [{"scene": 27, "beats": [{"asset": "ek/ek_x.jpg", "t0": 0, "t1": 3.5, "focus_x": 0.5, "credit": "NASA/JPL"}]}]
    `asset`, bolumler/<kod>/assets/ altında bir NASA fotoğrafı ya da (kırpılmış, sessiz) klip. Anlatıya dokunulmaz."""
    import shutil
    sys.path.insert(0, TOOLS)
    import kurul_render_props as krp
    import kurul_audio
    pub = os.path.join(ek, "assets", "public")
    n = 0
    for spec in sh.get("visual_beats") or []:
        sc = next((x for x in props["scenes"] if int(x["id"]) == int(spec["scene"])), None)
        if not sc:
            continue
        beats, kredi = [], []
        for i, b in enumerate(spec["beats"]):
            if not b.get("asset"):  # no picture: the schematic sits on the black space ground for this beat
                beats.append({"t0": float(b["t0"]), "t1": float(b["t1"]), "w": None, "h": None, "focus_x": 0.5, "src": None, "video": None,
                              **({"card": b["card"]} if b.get("card") else {})})
                continue
            src = os.path.join(ROOT, "bolumler", kod, "assets", b["asset"])
            if not os.path.exists(src):
                sys.exit(f"HATA: görsel adımı dosyası yok: {src}")
            ext = os.path.splitext(src)[1].lower()
            n += 1
            sz = krp.media_size(src)
            item = {"t0": float(b["t0"]), "t1": float(b["t1"]), "w": sz[0] if sz else None, "h": sz[1] if sz else None,
                    "focus_x": float(b.get("focus_x", 0.5)), "src": None, "video": None}
            if b.get("card"):  # overflow check (tools/kurul_kart_olcu.py): text width + padding <= card width, card inside the safe area
                import kurul_kart_olcu
                for hata in kurul_kart_olcu.kart_kontrol(b["card"]):
                    sys.exit(f"HATA: Short {sh.get('n')} sahne {sc['id']} kart taşması: {hata}")
            if b.get("label"):  # source label pill, visible from the beat's first frame (not delayed by the hook)
                item["label"] = b["label"]
            elif sh.get("real_photo_label") and any(g_.get("scene") == spec["scene"] and g_.get("asset") == b["asset"] and str(g_.get("etiket", "")).startswith("REAL PHOTO")
                                                    for g_ in sh.get("gorsel_plan") or []):  # short readable "REAL PHOTO" tag on tile photos (plans of 2026-12-12 and later)
                item["label"] = "REAL PHOTO"
            if b.get("label_top"):
                item["label_top"] = b["label_top"]
            if b.get("card"):   # our own graphic card (evidence / number / list / flow) drawn over the picture
                item["card"] = b["card"]
            if ext == ".mp4":
                dst = os.path.join(pub, "video", f"beat_{kod[-6:]}_{sc['id']}_{i}.mp4")
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy(src, dst)
                item["video"] = {"src": f"video/{os.path.basename(dst)}", "clip_s": round(kurul_audio.sure_olc(src), 3)}
            else:
                dst = os.path.join(pub, "images", f"beat_{kod[-6:]}_{sc['id']}_{i}{ext}")
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy(src, dst)
                item["src"] = f"images/{os.path.basename(dst)}"
            beats.append(item)
            if b.get("credit") and b["credit"] not in kredi:
                kredi.append(b["credit"])
        sc["beats"] = beats
        if spec.get("overlay_out_s") is not None:  # an overlay that belongs to the first picture must not stay on the next ones
            for ov in sc.get("overlays", []):
                ov["out_s"] = min(float(ov["out_s"]), float(spec["overlay_out_s"]))
        if kredi:
            sc["credit"] = " · ".join(kredi)
    return n


def kelimeli_altyazi(props, deney, kod):
    """Word timings from faster-whisper on the clean per-scene narration, aligned onto the script words (the text shown is the script's)."""
    import difflib
    from faster_whisper import WhisperModel
    model = WhisperModel(os.environ.get("KURUL_WHISPER", "base.en"), device="cpu", compute_type="int8")
    d = os.path.join(ROOT, "projects", kod, "assets", "audio", "scenes")
    duy = []  # (normalised word, start, end) on the Short timeline
    norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    for sc in props["scenes"]:
        seg, _ = model.transcribe(os.path.join(d, f"scene_{int(sc['id']):03d}.wav"), word_timestamps=True, language="en")
        for s in seg:
            duy += [(norm(w.word), sc["start_s"] + w.start, sc["start_s"] + w.end) for w in s.words]
    anahtar = {norm(k) for k in deney.get("keywords", [])}
    kel = []  # every caption word in order: [caption index, line, word, t0, t1]
    for ci, c in enumerate(props["captions"]):
        for li, satir in enumerate(c["text"].split("\n")):
            kel += [[ci, li, w, None, None] for w in satir.split()]
    sm = difflib.SequenceMatcher(a=[norm(k[2]) for k in kel], b=[x[0] for x in duy], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            kel[i + k][3], kel[i + k][4] = duy[j + k][1], duy[j + k][2]
    eslesen = sum(1 for k in kel if k[3] is not None)
    for i, k in enumerate(kel):  # words the recogniser spelled differently: spread between their neighbours
        if k[3] is None:
            c = props["captions"][k[0]]
            once = kel[i - 1][4] if i and kel[i - 1][4] is not None else c["from_s"]
            sonra = next((x[3] for x in kel[i + 1:] if x[3] is not None), c["to_s"])
            kalan = next((m for m, x in enumerate(kel[i:]) if x[3] is not None), len(kel) - i)
            adim = max(0.05, (sonra - once) / max(1, kalan))
            k[3], k[4] = once, once + adim
    for ci, c in enumerate(props["captions"]):
        ws = [k for k in kel if k[0] == ci]
        c["words"] = [{"w": k[2], "from_s": round(k[3], 3), "to_s": round(k[4], 3), "line": k[1], "key": norm(k[2]) in anahtar} for k in ws]
    print(f"KELİME ZAMANI: {eslesen}/{len(kel)} kelime sesten eşlendi, kalanı komşularına göre dağıtıldı")


def srt_yaz(captions, path):
    """Short'un altyazılarını (Short zaman çizelgesine göre, yalnızca İngilizce) SRT olarak yazar."""
    def tc(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    blok = []
    for i, c in enumerate(captions, 1):
        blok.append(f"{i}\n{tc(c['from_s'])} --> {tc(c['to_s'])}\n{c['text']}\n")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(blok))


def sahne_metninden(props, prod):
    metin = {int(s["id"]): s.get("narration", "") for s in prod["scenes"]}
    cues = []
    for s in props["scenes"]:
        t0, t1 = s["start_s"], s["start_s"] + max(0.5, s["duration_s"] - 0.4)
        if metin.get(s["id"]):
            cues.append((t0, t1, metin[s["id"]]))
    return cues


def uretim_ve_sahneler(kod, n, sh, prod, ar, ek):
    """Returns (production path or None, `--scenes` argument). A Short with a `synth_scene` (hook line + following sentence(s) as ONE
    scene, see tools/kurul_hook_tts.py) gets its own production file in which the parts are replaced by that scene."""
    ilk, son = ar
    ss = sh.get("synth_scene")
    cut = {int(x) for x in sh.get("cut_scenes") or []}  # scenes of the range left out of this Short (length)
    if not ss and not cut:
        return None, f"{ilk}-{son}"
    ss = ss or {"id": -1, "parts": []}
    parts = [int(x) for x in ss["parts"]]
    sid = int(ss["id"])
    wav_json = os.path.join(ek, "assets", "audio", "scenes", f"scene_{sid:03d}.json")
    wav = wav_json[:-5] + ".wav"
    if parts and not (os.path.exists(wav) and os.path.exists(wav_json)):
        sys.exit(f"HATA: birleşik sahne sesi yok: {wav} (önce tools/kurul_hook_tts.py {kod})")
    import soundfile as sf
    hl = sh.get("hook_line") or {}
    text = " ".join(next((x.get("narration", "") for x in prod["scenes"] if int(x["id"]) == p), hl.get("text", "") if p == int(hl.get("id", -1)) else "") for p in parts)
    new = None if not parts else {"id": sid, "narration": text, "purpose": "cutaway", "motion": "", "transition": "cut", "media": "photo", "image": None, "video": None,
           "schematic": None, "ai_prompt": None, "overlays": [], "evidence_tracker": None,
           "duration_s": round((lambda i: i.frames / i.samplerate)(sf.info(wav)), 3)} if parts else None
    out, placed = [], not parts
    for x in prod["scenes"]:
        if int(x["id"]) in cut:
            continue
        if int(x["id"]) in parts:
            if not placed:
                out.append(new)
                placed = True
            continue
        out.append(x)
    if not placed:
        sys.exit(f"HATA: Short {n}: synth_scene parçaları production.json'da yok: {parts}")
    path = os.path.join(ek, f"production_short{n}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({**prod, "scenes": out}, f, ensure_ascii=False, indent=1)
    ids = []
    for x in out:
        i = int(x["id"])
        if i == sid or (ilk <= i <= son and i not in cut):
            ids.append(i)
    # compact "a-b" ranges
    rng, k = [], 0
    while k < len(ids):
        j = k
        while j + 1 < len(ids) and ids[j + 1] == ids[j] + 1:
            j += 1
        rng.append(f"{ids[k]}-{ids[j]}" if j > k else str(ids[k]))
        k = j + 1
    return path, ",".join(rng)


def cues_segmentlerden(props, kod):
    """Caption cues from the per-scene wav/json segment timings (tools/kurul_voice.py / kurul_hook_tts.py): exact for the Short's own timeline."""
    cues = []
    d = os.path.join(ROOT, "projects", kod, "assets", "audio", "scenes")
    for sc in props["scenes"]:
        jp = os.path.join(d, f"scene_{int(sc['id']):03d}.json")
        if not os.path.exists(jp):
            return []
        for g in oku(jp)["segments"]:
            cues.append((sc["start_s"] + g["start"], sc["start_s"] + g["end"], g["text"]))
    return cues


def cmd(kod, n, sh, prod, ar, props_only, concurrency, narration_file=None):
    ilk, son = ar
    ek = os.path.join(ROOT, "projects", kod)
    suffix = f"_short{n}"
    prod_yol, sahne_arg = uretim_ve_sahneler(kod, n, sh, prod, ar, ek)
    komut_p = [sys.executable, os.path.join(TOOLS, "kurul_render_props.py"), kod, "--scenes", sahne_arg,
               "--suffix", suffix, "--music-fade-in", str(SHORT_FADE_IN), "--music-fade-out", str(SHORT_FADE_OUT)]
    if prod_yol:
        komut_p += ["--production", prod_yol]
    if narration_file:
        komut_p += ["--narration-file", narration_file]
    if sh.get("first_backdrop_scene"):  # bright opening frame: this scene's picture sits behind the first scene (kanal/ogrenilenler.md C-a)
        komut_p += ["--first-backdrop", str(int(sh["first_backdrop_scene"]))]
    r = subprocess.run(komut_p, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"HATA: Short {n} props üretilemedi:\n{r.stdout}\n{r.stderr}")
    props_path = os.path.join(ek, f"render_props{suffix}.json")
    props = oku(props_path)
    toplam = props["totalSeconds"]
    if toplam > 55:
        print(f"UYARI: Short {n} {toplam:.1f} sn — 55 sn üstü kabul edilmez (kanal/ogrenilenler.md C-c); kesimi kısalt")
    elif toplam > 50:
        print(f"UYARI: Short {n} {toplam:.1f} sn — 50 sn üstü 'major'; hedef 40-45 sn")

    cues, kaynak_adi = cues_segmentlerden(props, kod), "sahne ses segmentleri"
    if not cues:
        srt = srt_oku(os.path.join(ROOT, "bolumler", kod, "subtitles_en.srt"))
        kaynak = props.get("sourceStartS", 0.0)
        cues = [(t0 - kaynak, t1 - kaynak, m) for t0, t1, m in srt if t1 > kaynak and t0 < kaynak + toplam]
        kaynak_adi = "subtitles_en.srt"
    if not cues:
        cues, kaynak_adi = sahne_metninden(props, prod), "sahne metni"
    hook = dict(sh.get("hook") or {})
    props.update({"hook": {"text": hook.get("text", ""), **({"sub": hook["sub"]} if hook.get("sub") else {}), **({"size": hook["size"]} if hook.get("size") else {})},
                  "captions": altyazilar(cues, toplam), "endCard": sh.get("end_card") or "Full episode on the channel",
                  "hookSeconds": 2, "endSeconds": 2})
    if sh.get("no_episode_overlays"):  # the episode's 16:9 text does not belong on a Short that has its own pictures and cards
        for sc_ in props["scenes"]:
            sc_["overlays"], sc_["evidence_tracker"] = [], None
    gorsel_adimlari_uygula(props, sh, kod, ek)
    son = props["scenes"][-1]  # kapanış kartının altında etiket/kart kalmasın
    son["overlays_until"] = max(0, round(son["duration_s"] * props["fps"]) - round(float(props.get("endSeconds", 2)) * props["fps"]))
    deney = sh.get("experiment")
    if deney:  # trial elements, only where the plan asks for them
        kelimeli_altyazi(props, deney, kod)
        props["hookSeconds"] = float(deney.get("hook_seconds", 2))
        baslar = {int(s["id"]): s["start_s"] for s in props["scenes"]}
        props["experiment"] = {"steps": [{"from_s": baslar[int(a["scene"])], "label": a["label"]} for a in deney.get("steps", [])],
                               "captionY": deney.get("caption_y", 1150), "creditBottomY": deney.get("credit_bottom_y", 1310)}
    for sc_ in props["scenes"]:  # beats with our own labels/cards replace the episode's overlays of that scene (no double text)
        if any(b_.get("card") or b_.get("label") for b_ in sc_.get("beats") or []):
            sc_["overlays"], sc_["evidence_tracker"] = [], None
    # overlays (lower thirds etc.) must not run into the end card
    son_s = toplam - 2.1
    for sc_ in props["scenes"]:
        for ov_ in sc_.get("overlays", []):
            ov_["out_s"] = max(0.0, min(float(ov_["out_s"]), son_s - sc_["start_s"]))
        sc_["overlays"] = [o for o in sc_.get("overlays", []) if o["out_s"] - float(o["in_s"]) > 0.4]
    # iki satırdan fazlası olmamalı (parcala bunu garanti eder; yine de doğrula)
    assert all(c["text"].count("\n") < MAX_LINES for c in props["captions"])
    with open(props_path, "w", encoding="utf-8") as f:
        json.dump(props, f, ensure_ascii=False, indent=1)
    print(f"SHORT {n}: sahneler {ilk}-{son}, {toplam:.1f} sn, {len(props['captions'])} altyazı ({kaynak_adi}) → {props_path}")
    if props_only:
        return
    cikti = os.path.join(ROOT, "bolumler", kod, "shorts", f"short_{n}.mp4")
    srt_yaz(props["captions"], os.path.join(ROOT, "bolumler", kod, "shorts", f"short_{n}.srt"))
    os.makedirs(os.path.dirname(cikti), exist_ok=True)
    komut = ["npx", "remotion", "render", "src/index.tsx", "RebelShort", cikti, f"--props={props_path}",
             f"--public-dir={os.path.join(ek, 'assets', 'public')}", f"--concurrency={concurrency}", "--codec=h264",
             "--audio-codec=aac", "--crf=18"]
    if os.environ.get("REMOTION_BROWSER_EXECUTABLE"):
        komut.append(f"--browser-executable={os.environ['REMOTION_BROWSER_EXECUTABLE']}")
    subprocess.run(komut, cwd=REMOTION, check=True)
    print(f"RENDER: {os.path.relpath(cikti, ROOT)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kod")
    ap.add_argument("--only", type=int, default=None, help="yalnızca bu Short")
    ap.add_argument("--props-only", action="store_true", help="render etme, yalnızca props üret")
    ap.add_argument("--concurrency", type=int, default=2)
    ap.add_argument("--narration-file", default=None,
                    help="anlatı sesi için bu dosyanın (ör. final.mp4) sesini kullan; sahne wav'ları gerekmez")
    a = ap.parse_args()
    ep = os.path.join(ROOT, "bolumler", a.kod)
    sp = oku(os.path.join(ep, "shorts_plani.json"))
    prod = oku(os.path.join(ep, "production.json"))
    for sh in sp.get("shorts", []):
        n = int(sh["n"])
        if a.only and n != a.only:
            continue
        sc = sh["scenes"]
        if isinstance(sc, str):
            lo, _, hi = sc.partition("-")
            ar = (int(lo), int(hi))
        else:
            ar = (int(sc[0]), int(sc[1]))
        cmd(a.kod, n, sh, prod, ar, a.props_only, a.concurrency, a.narration_file)


if __name__ == "__main__":
    main()
