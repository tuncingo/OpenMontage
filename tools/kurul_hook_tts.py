#!/usr/bin/env python3
"""Short-only opening lines ("hook_line") narrated with the SAME Kokoro voice/speed/settings as the episode (kanal/ayarlar.json narration_*).

shorts_plani.json:  {"shorts": [{"n": 1, "hook_line": {"id": 101, "text": "Picture a floor of tiles running to the horizon."}, ...}]}
Writes projects/<kod>/assets/audio/scenes/scene_<id>.wav + .json (same format as tools/kurul_voice.py; sentence gap embedded as tail).
Usage: .venv/bin/python tools/kurul_hook_tts.py <kod>"""
from __future__ import annotations
import json, os, sys
import numpy as np
import soundfile as sf
ROOT = os.environ.get("KURUL_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from tools.audio import narration  # noqa: E402
import kurul_voice  # noqa: E402


def _read(out, sid):
    d, sr = sf.read(os.path.join(out, f"scene_{sid:03d}.wav"), dtype="float32")
    if d.ndim > 1:
        d = d.mean(axis=1)
    return d, sr, json.load(open(os.path.join(out, f"scene_{sid:03d}.json"), encoding="utf-8"))


def synth_scene(out, prod, spec):
    planned = {int(x["id"]): float(x.get("duration_s") or 0) for x in prod["scenes"]}
    texts = {int(x["id"]): x.get("narration", "") for x in prod["scenes"]}
    audio, segs, t, sr0 = [], [], 0.0, None
    for pid in spec["parts"]:
        d, sr, j = _read(out, int(pid))
        sr0 = sr0 or sr
        assert sr == sr0
        dur = max(planned.get(int(pid), 0.0), len(d) / sr)
        segs += [{"text": g["text"], "start": round(t + g["start"], 3), "end": round(t + g["end"], 3)} for g in j["segments"]]
        audio.append(np.concatenate([d, np.zeros(int(round((dur - len(d) / sr) * sr)), dtype=np.float32)]))
        t += dur
    sid = int(spec["id"])
    sf.write(os.path.join(out, f"scene_{sid:03d}.wav"), np.concatenate(audio), sr0)
    json.dump({"id": sid, "boundary": "par", "speech_s": segs[-1]["end"], "segments": segs},
              open(os.path.join(out, f"scene_{sid:03d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return t


def main(kod):
    sp = json.load(open(os.path.join(ROOT, "bolumler", kod, "shorts_plani.json"), encoding="utf-8"))
    out = os.path.join(ROOT, "projects", kod, "assets", "audio", "scenes")
    os.makedirs(out, exist_ok=True)
    cfg = narration.load_settings()
    sorunlar = narration.voice_mismatches(cfg)
    if sorunlar:
        sys.exit("SES KONTROLÜ BAŞARISIZ:\n  - " + "\n  - ".join(sorunlar))
    from kokoro_onnx import Kokoro
    kokoro = Kokoro(os.environ.get("KOKORO_MODEL", "/home/user/kokoro-models/kokoro-v1.0.onnx"),
                    os.environ.get("KOKORO_VOICES", "/home/user/kokoro-models/voices-v1.0.bin"))
    gap = float(cfg["narration_sentence_gap_s"])
    prod = json.load(open(os.path.join(ROOT, "bolumler", kod, "production.json"), encoding="utf-8"))
    for sh in sp.get("shorts", []):
        hl = sh.get("hook_line")
        if not hl:
            continue
        sid, text = int(hl["id"]), kurul_voice.norm(hl["text"])
        audio, sr, segs = kurul_voice.synth_sentences(kokoro, text, cfg)
        speech = len(audio) / sr
        clip = np.concatenate([audio, np.zeros(int(round(gap * sr)), dtype=np.float32)])
        sf.write(os.path.join(out, f"scene_{sid:03d}.wav"), clip, sr)
        json.dump({"id": sid, "boundary": "sent", "speech_s": round(speech, 3),
                   "segments": [{"text": s, "start": round(b, 3), "end": round(e, 3)} for s, b, e in segs]},
                  open(os.path.join(out, f"scene_{sid:03d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"HOOK SESİ: Short {sh['n']} sahne {sid}: \"{text}\" ({len(text.split())} kelime) {speech:.2f} sn konuşma + {gap} sn · "
              f"{cfg['narration_voice']} x{cfg['narration_speed']} {cfg['narration_lang']}")


def synth_all(kod):
    sp = json.load(open(os.path.join(ROOT, "bolumler", kod, "shorts_plani.json"), encoding="utf-8"))
    prod = json.load(open(os.path.join(ROOT, "bolumler", kod, "production.json"), encoding="utf-8"))
    out = os.path.join(ROOT, "projects", kod, "assets", "audio", "scenes")
    for sh in sp.get("shorts", []):
        if sh.get("synth_scene"):
            d = synth_scene(out, prod, sh["synth_scene"])
            print(f"BİRLEŞİK SAHNE: Short {sh['n']} sahne {sh['synth_scene']['id']} = {sh['synth_scene']['parts']} → {d:.2f} sn")


if __name__ == "__main__":
    main(sys.argv[1])
    synth_all(sys.argv[1])
