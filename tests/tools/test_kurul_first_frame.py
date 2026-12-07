"""tools/kurul_luma.py (Short ilk kare parlaklık kontrolü) and the first-scene / duration checks of `kurul.py shorts-kontrol`."""
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg gerekli")


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


luma = _load("kurul_luma")
kurul = _load("kurul")

# Real measurements of frame 0 of the four Venus Shorts as published on 2026-12-04/05 (kanal/ogrenilenler.md, section C).
# The lava tube Short (65 views, 66.95 % average viewed) was the bright one; the other three had a dark opening frame.
OLCULEN = {
    "venus_short1_backwards": 23.4,
    "venus_short2_ring": 21.9,
    "venus_short3_117days": 9.9,
    "venus_short4_lava_tube": 80.6,
}


def _renk_videosu(tmp_path, ad, renk):
    p = tmp_path / ad
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={renk}:s=216x384:d=1:r=30",
                    "-pix_fmt", "yuv420p", str(p)], check=True)
    return str(p)


def _renk_png(tmp_path, ad, renk):
    p = tmp_path / ad
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={renk}:s=64x64:d=1", "-frames:v", "1", str(p)],
                   check=True)
    return str(p)


def test_luma_hesapla_bilinen_degerler():
    assert luma.luma_hesapla(bytes([0, 0, 0] * 10)) == pytest.approx(0.0)
    assert luma.luma_hesapla(bytes([255, 255, 255] * 10)) == pytest.approx(255.0)
    assert luma.luma_hesapla(bytes([0, 255, 0] * 10)) == pytest.approx(0.7152 * 255)  # BT.709


def test_esik_olculen_degerlerin_arasinda_ve_ortada():
    esik = luma.varsayilan_esik()
    gecmeyen = [v for k, v in OLCULEN.items() if k != "venus_short4_lava_tube"]
    assert max(gecmeyen) < esik <= OLCULEN["venus_short4_lava_tube"]
    # eşik rastgele değil: geçmeyenlerin en yükseği ile geçenin ortası (±1)
    assert abs(esik - (max(gecmeyen) + OLCULEN["venus_short4_lava_tube"]) / 2) <= 1.0


def test_video_ilk_kare_parlak_gecer_koyu_kalir(tmp_path):
    parlak = _renk_videosu(tmp_path, "parlak.mp4", "0xE0A040")
    koyu = _renk_videosu(tmp_path, "koyu.mp4", "0x12100C")
    assert luma.ilk_kare_luma(parlak) >= luma.varsayilan_esik()
    assert luma.ilk_kare_luma(koyu) < luma.varsayilan_esik()
    assert luma.main([parlak]) == 0
    assert luma.main([koyu]) == 1
    assert luma.main([parlak, koyu]) == 1  # biri kalırsa çıkış kodu 1


def test_png_kaydi(tmp_path):
    parlak = _renk_videosu(tmp_path, "p.mp4", "0xE0A040")
    out = luma.ilk_kareyi_kaydet(parlak, str(tmp_path / "onizleme" / "p_ilk_kare.png"))
    assert pathlib.Path(out).stat().st_size > 0
    assert luma.gorsel_luma(out) == pytest.approx(luma.ilk_kare_luma(parlak), abs=3)


def test_ilk_sahne_parlakligi_kendi_gorseli_ve_arka_plan(tmp_path):
    (tmp_path / "assets").mkdir()
    _renk_png(tmp_path / "assets", "scene_001.png", "0xE0A040")  # parlak ilk sahne
    _renk_png(tmp_path / "assets", "scene_002.png", "0x12100C")  # koyu sahne
    _renk_png(tmp_path / "assets", "scene_009.png", "0xE0A040")  # parlak arka plan adayı
    d = str(tmp_path)
    parlak, _ = kurul.ilk_sahne_parlakligi(d, {}, 1)
    assert parlak >= luma.varsayilan_esik()
    # şematik (görselsiz) ilk sahne: arka plan olarak first_backdrop_scene kullanılır, yoksa değer yok
    assert kurul.ilk_sahne_parlakligi(d, {}, 5) == (None, None)
    arka, ad = kurul.ilk_sahne_parlakligi(d, {"first_backdrop_scene": 9}, 5)
    assert ad == "scene_009.png" and arka == pytest.approx(luma.gorsel_luma(str(tmp_path / "assets" / "scene_009.png")) * 1.0, abs=0.5)
    # backdrops.json eşlemesi
    (tmp_path / "backdrops.json").write_text(json.dumps({"5": 2}), encoding="utf-8")
    koyu, ad = kurul.ilk_sahne_parlakligi(d, {}, 5)
    assert ad == "scene_002.png" and koyu < luma.varsayilan_esik()


def test_sure_esikleri_ayarlarda():
    a = json.loads((ROOT / "kanal" / "ayarlar.json").read_text(encoding="utf-8"))
    assert (a["short_target_min_s"], a["short_target_max_s"]) == (40, 45)
    assert a["short_major_s"] == 50 and a["short_max_s"] == 55


# ---------------------------------------------------------------- tüm video istatistiği (kanal/ogrenilenler.md, bölüm C-g)
# Calibration set measured on 2026-12-06 (python3 tools/kurul_luma.py --tablo ...): (mean luma, p10 luma) per second of video.
IYI = {  # strong channel Shorts: Mercury "SHRINKING" (560-629 views), Mercury "GLITCH" (221-231), Venus lava tube (66.95 % avg viewed)
    "merkur_short1_23km": (89.0, 43.4),
    "merkur_short3_glitch": (73.6, 28.5),
    "venus_short4_lava_tube": (63.5, 28.0),
}
KOTU = {  # Venus Shorts with dark middle scenes / dark opening (41.67 % stayed for Short 1)
    "venus_short1_backwards": (43.2, 22.3),
    "venus_short2_ring_ilk_surum": (33.3, 15.5),
    "venus_short3_117days_ilk_surum": (22.5, 11.8),
    "venus_short2_ring_ikinci_surum": (48.9, 15.5),
    "venus_short3_117days_ikinci_surum": (56.6, 22.2),
}


def _iki_parcali_video(tmp_path, ad, renk1, s1, renk2, s2):
    p = tmp_path / ad
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={renk1}:s=108x192:d={s1}:r=10",
                    "-f", "lavfi", "-i", f"color=c={renk2}:s=108x192:d={s2}:r=10",
                    "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0", "-pix_fmt", "yuv420p", str(p)], check=True)
    return str(p)


def test_esikler_iyi_ve_kotu_videolari_ayirir_ve_ortada():
    ort, p10 = luma.ayar("short_mean_luma_min", 0), luma.ayar("short_p10_luma_min", 0)
    for ad, (o, q) in IYI.items():
        assert o >= ort and q >= p10, ad
    for ad, (o, q) in KOTU.items():
        assert o < ort or q < p10, ad
    # eşik rastgele değil: kötülerin en yükseği ile iyilerin en düşüğünün ortası (±1)
    assert abs(ort - (max(v[0] for v in KOTU.values()) + min(v[0] for v in IYI.values())) / 2) <= 1.0
    assert abs(p10 - (max(v[1] for v in KOTU.values()) + min(v[1] for v in IYI.values())) / 2) <= 1.0


def test_yuzdelik():
    assert luma.yuzdelik([5], 10) == 5
    assert luma.yuzdelik([0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], 10) == pytest.approx(10)
    assert luma.yuzdelik([10, 20], 50) == pytest.approx(15)


def test_tek_ton_orani_turuncu_ve_mavi():
    turuncu = bytes([200, 110, 40] * 400)  # hue ~ 26 derece, doygun
    mavi = bytes([40, 90, 200] * 400)
    gri = bytes([120, 120, 120] * 400)
    siyah = bytes([0, 0, 0] * 400)
    assert luma.tek_ton_orani(turuncu) > 0.95
    assert luma.tek_ton_orani(mavi) < 0.05
    assert luma.tek_ton_orani(gri) < 0.05
    assert luma.tek_ton_orani(siyah) == 0.0


def test_video_istatistik_saniye_basina(tmp_path):
    v = _iki_parcali_video(tmp_path, "iki.mp4", "0x000000", 1, "0xE0A040", 3)  # 1 sn siyah + 3 sn parlak turuncu
    st = luma.video_istatistik(v)
    assert st["kare_sayisi"] == 4
    assert st["luma_min"] < 5 and st["luma"][-1] > 100
    assert st["luma_ort"] == pytest.approx(sum(st["luma"]) / 4)
    assert st["luma_p10"] < st["luma_ort"]
    assert st["tek_ton_sn"] == 3 and st["tek_ton_en_uzun"] == 3  # turuncu saniyeler tek tonlu sayılır, siyah sayılmaz


def test_main_tum_video_kontrolu(tmp_path):
    iyi = _iki_parcali_video(tmp_path, "iyi.mp4", "0x4A90D0", 2, "0xE0A040", 2)  # her saniye parlak
    kotu_ort = _iki_parcali_video(tmp_path, "kotu.mp4", "0xE0A040", 1, "0x14100C", 5)  # ilk kare parlak, sonrası koyu
    assert luma.main([iyi]) == 0
    assert luma.main([kotu_ort]) == 1  # ilk kare geçse de ortalama / p10 kalır
    assert luma.main([kotu_ort, "--ilk-kare-only"]) == 0
    assert luma.main(["--tablo", iyi]) == 0


def test_ilk_sahne_gorsel_adimi_oncelikli(tmp_path):
    (tmp_path / "assets" / "ek").mkdir(parents=True)
    _renk_png(tmp_path / "assets" / "ek", "parlak.png", "0xE0A040")
    _renk_png(tmp_path / "assets", "scene_007.png", "0x12100C")  # sahnenin kendi görseli koyu
    sh = {"visual_beats": [{"scene": 7, "beats": [{"asset": "ek/parlak.png", "t0": 0, "t1": 3}]}]}
    deger, ad = kurul.ilk_sahne_parlakligi(str(tmp_path), sh, 7)
    assert ad == "parlak.png" and deger >= luma.varsayilan_esik()
    deger, ad = kurul.ilk_sahne_parlakligi(str(tmp_path), {}, 7)  # adım yoksa sahnenin kendi görseli
    assert ad == "scene_007.png" and deger < luma.varsayilan_esik()


# ---------------------------------------------------------------- "cam gibi" (düz beyaz/gri, dokusuz) kareler (bölüm C-j)
# Measured 2026-12-07 with `python3 tools/kurul_luma.py --tablo ...`: p10 of the texture of the grey/white seconds, and number of glass seconds.
GRI_DOKU_P10 = {  # videos that have grey/white seconds
    "merkur_short1_23km": 6.22,   # good
    "merkur_short3_glitch": 6.46,  # good
    "venus_short2_ring_3_render": 4.03,  # bad: Mariner 10 white globe, grey WISPR clip
    "venus_short3_117days_3_render": 2.54,  # bad: Mariner 10 white globe, MESSENGER white orb
}
CAM_SN = {"merkur_short1_23km": 0, "merkur_short3_glitch": 0, "venus_short4_lava_tube": 0,
          "venus_short2_ring_3_render": 7, "venus_short3_117days_3_render": 7}
# Frame level (seconds): flat glass frames reach at most 5.01, textured grey frames of the good Shorts start at 5.83.
CAM_KARE_EN_YUKSEK, GRI_KARE_EN_DUSUK = 5.01, 5.83


def _gurultu_videosu(tmp_path, ad, grilik):
    """Dokulu gri video: gürültü + ortalama gri."""
    p = tmp_path / ad
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={grilik}:s=108x192:d=2:r=10", "-vf",
                    "noise=c0s=60:c0f=t+u,format=yuv420p", str(p)], check=True)
    return str(p)


def test_cam_esikleri_olculen_degerlerin_ortasinda():
    gri_min = luma.ayar("short_p10_gray_texture_min", 0)
    iyi = [v for k, v in GRI_DOKU_P10.items() if k.startswith("merkur")]
    kotu = [v for k, v in GRI_DOKU_P10.items() if k.startswith("venus")]
    assert max(kotu) < gri_min <= min(iyi)
    assert abs(gri_min - (max(kotu) + min(iyi)) / 2) <= 0.1
    tek = luma.ayar("glass_max_texture", 0)
    assert CAM_KARE_EN_YUKSEK < tek <= GRI_KARE_EN_DUSUK
    assert abs(tek - (CAM_KARE_EN_YUKSEK + GRI_KARE_EN_DUSUK) / 2) <= 0.1
    en_cok = luma.ayar("short_max_glass_seconds", -1)
    assert max(v for k, v in CAM_SN.items() if k.startswith(("merkur", "venus_short4"))) <= en_cok < min(v for k, v in CAM_SN.items() if "render" in k)


def test_kare_doku_duz_ve_dokulu():
    w, h = 108, 192
    duz_beyaz = bytes([235, 235, 235] * (w * h))
    duz_turuncu = bytes([200, 120, 40] * (w * h))
    cizgili = bytes(([60, 60, 60] * w + [220, 220, 220] * w) * (h // 2))  # satır satır koyu/açık: yüksek doku
    d, sat, alan = luma.kare_doku(w, h, duz_beyaz)
    assert d == 0 and sat == pytest.approx(0, abs=0.01) and alan == pytest.approx(1)
    assert luma.cam_kare_mi(d, sat, alan)  # düz beyaz = cam gibi
    d2, sat2, alan2 = luma.kare_doku(w, h, duz_turuncu)
    assert not luma.cam_kare_mi(d2, sat2, alan2)  # düz ama doygun renk: cam gibi değil (tek ton bilgisi ayrı)
    d3, sat3, alan3 = luma.kare_doku(w, h, cizgili)
    assert d3 > 20 and not luma.cam_kare_mi(d3, sat3, alan3)
    assert luma.kare_doku(w, h, bytes(w * h * 3))[2] == 0  # siyah kare: resim alanı yok
    assert not luma.cam_kare_mi(0.0, 0.0, 0.0)


def test_video_duz_gri_cam_gibi_ve_main_uyarir(tmp_path):
    duz = _iki_parcali_video(tmp_path, "duz.mp4", "0xE8E8E8", 3, "0xE8E8E8", 3)
    dokulu = _gurultu_videosu(tmp_path, "dokulu.mp4", "0xC8C8C8")
    st = luma.video_istatistik(duz)
    assert st["cam_sn"] == 6 and st["gri_sn"] == 6 and st["gri_doku_p10"] < 1
    assert luma.main([duz]) == 1  # parlak ama düz: ışık eşiğini geçse de cam gibi uyarısı
    st2 = luma.video_istatistik(dokulu)
    assert st2["cam_sn"] == 0 and st2["gri_doku_p10"] > luma.ayar("short_p10_gray_texture_min", 0)
    assert luma.main([dokulu]) == 0


# ---------------------------------------------------------------- uzun videolar (bölüm D): 2 sn'de bir kare, long_* eşikleri
def _uzun_video(tmp_path, ad, renk, sure, gurultu=True):
    p = tmp_path / ad
    vf = "noise=c0s=60:c0f=t+u,format=yuv420p" if gurultu else "format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={renk}:s=108x192:d={sure}:r=1", "-vf", vf, str(p)], check=True)
    return str(p)


def test_ornekleme_adimi_kisa_ve_uzun():
    assert luma.ornekleme_adimi(59) == 1 and luma.ornekleme_adimi(120) == 1
    assert luma.ornekleme_adimi(121) == 2 and luma.ornekleme_adimi(462) == 2


def test_long_esikleri_ayarlarda_ve_short_ile_ayni_ilkeyle():
    a = json.loads((ROOT / "kanal" / "ayarlar.json").read_text(encoding="utf-8"))
    for k in ("long_video_min_s", "long_sample_step_s", "long_first_frame_min_luma", "long_mean_luma_min", "long_p10_luma_min",
              "long_p10_gray_texture_min", "long_max_glass_share"):
        assert k in a, k
    # Shorts'un kalibre eşikleri uzun videoya aynen uygulanır; cam payı: kötü Shorts %21-26, iyiler %0 -> orta nokta ~%10
    assert a["long_mean_luma_min"] == a["short_mean_luma_min"] and a["long_p10_luma_min"] == a["short_p10_luma_min"]
    assert a["long_p10_gray_texture_min"] == a["short_p10_gray_texture_min"] and a["long_first_frame_min_luma"] == a["short_first_frame_min_luma"]
    assert 0 < a["long_max_glass_share"] <= (7 / 33 + 0) / 2 + 0.01


def test_uzun_video_orneklenir_ve_long_esikleri_uygulanir(tmp_path):
    iyi = _uzun_video(tmp_path, "iyi_uzun.mp4", "0xC8A060", 130)  # 130 sn, parlak ve dokulu
    st = luma.video_istatistik(iyi)
    assert st["uzun"] and st["adim_s"] == 2 and st["kare_sayisi"] in (65, 66) and st["sure_s"] == pytest.approx(130, abs=1)
    assert st["cam_sn"] == 0 and st["cam_pay"] == 0
    assert luma.main([iyi]) == 0
    koyu = _uzun_video(tmp_path, "koyu_uzun.mp4", "0x14100C", 130)
    assert luma.main([koyu]) == 1  # long_mean_luma_min / long_p10_luma_min / ilk kare


def test_uzun_videoda_cam_payi_oransaldir(tmp_path):
    duz = _uzun_video(tmp_path, "duz_uzun.mp4", "0xE8E8E8", 130, gurultu=False)
    st = luma.video_istatistik(duz)
    assert st["uzun"] and st["cam_pay"] == pytest.approx(1.0)
    assert luma.main([duz]) == 1
    assert luma.main(["--tablo", duz]) == 0
