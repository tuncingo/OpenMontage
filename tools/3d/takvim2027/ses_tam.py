"""Bölüm sesi: gerçek telsiz diyaloğu (0-4,1 sn) + kısık motor sesi + anlatım (-14 LUFS) + müzik (~20 dB altta).
ses_tam.py <kod> <çalışma klasörü>  (önce ses.sh, sonra acilis.sh: s1.wav, r.wav, r1.wav)"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT + "/tools")
import kurul_audio as ka
from audio import narration
KOD, W = sys.argv[1:3]; B = json.load(open(f"{W}/bolum.json")); T = B["toplam_kare"] / B["fps"]; A = f"{ROOT}/projects/{KOD}/assets/audio/scenes/scene_%03d.wav"; cfg = narration.load_settings()
P = [sf.read(A % s["id"], dtype="float32") for s in B["sahneler"] if os.path.exists(A % s["id"])]; sr = P[0][1]; x = np.concatenate([p for p, _ in P])
sf.write(f"{W}/anl0.wav", x, sr); print("anlatım LUFS / tepe:", narration.normalize_loudness(f"{W}/anl0.wav", f"{W}/anl1.wav", cfg["narration_lufs"], cfg["narration_true_peak_db"]))
ilk = int(B["anlatim_basi"] * 1000)
ka.yatak_yap(ka.muzik_sec(KOD), T - 4.0, f"{W}/muz.wav", anlatim_lufs=cfg["narration_lufs"], fade_in_s=2.5, fade_out_s=3.5)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/anl1.wav", "-i", f"{W}/s1.wav", "-i", f"{W}/r.wav", "-i", f"{W}/muz.wav", "-i", f"{W}/r1.wav", "-filter_complex",
  f"[0]aresample=48000,aformat=channel_layouts=stereo,adelay={ilk}:all=1[n];[1]aformat=channel_layouts=stereo[a];[2]aformat=channel_layouts=stereo,volume=-9dB,adelay=4050:all=1[r];[3]aformat=channel_layouts=stereo,adelay=4000:all=1[m];[4]aformat=channel_layouts=stereo,adelay=2900:all=1[r1];[n][a][r][m][r1]amix=inputs=5:normalize=0,apad,atrim=0:{T:.3f},alimiter=limit=0.84:level=0[o]",
  "-map", "[o]", "-ar", "48000", "-ac", "2", f"{W}/tam.wav"], check=True)
print("karışım LUFS / tepe:", ka.lufs_olc(f"{W}/tam.wav"), "müzik:", ka.lufs_olc(f"{W}/muz.wav")[0], f"süre {ka.sure_olc(W + '/tam.wav'):.2f} / {T:.2f}")
