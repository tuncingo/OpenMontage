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
    assert ad == "scene_009.png" and arka == pytest.approx(luma.gorsel_luma(str(tmp_path / "assets" / "scene_009.png")) * 0.95, abs=0.5)
    # backdrops.json eşlemesi
    (tmp_path / "backdrops.json").write_text(json.dumps({"5": 2}), encoding="utf-8")
    koyu, ad = kurul.ilk_sahne_parlakligi(d, {}, 5)
    assert ad == "scene_002.png" and koyu < luma.varsayilan_esik()


def test_sure_esikleri_ayarlarda():
    a = json.loads((ROOT / "kanal" / "ayarlar.json").read_text(encoding="utf-8"))
    assert (a["short_target_min_s"], a["short_target_max_s"]) == (40, 45)
    assert a["short_major_s"] == 50 and a["short_max_s"] == 55
