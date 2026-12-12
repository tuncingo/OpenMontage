"""tools/kurul_gorsel_denetim.py: görsel plan denetimi (kanal/ogrenilenler.md bölüm E) ve kurul_luma yöntem uyarıları."""
import importlib.util
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


den = _load("kurul_gorsel_denetim")
AYAR = json.loads((ROOT / "kanal" / "ayarlar.json").read_text(encoding="utf-8"))


def sahne(i, tur, sure=6, **kw):
    s = {"id": i, "duration_s": sure, "tur": tur, "kaynak": "NASA SVS 14095", "lisans": "NASA kamu malı",
         "etiket": "ILLUSTRATION (NASA animation)", "gorsel_olay": ["zoom"]}
    s.update(kw)
    return s


def iyi_plan(n=24):
    turler = ["capa", "gercek_veri", "misyon", "diyagram", "dunya_benzetmesi", "renkli_ara", "olcek", "sayi"]
    return {"scenes": [sahne(i + 1, turler[i % len(turler)], etiket="REAL PHOTO" if turler[i % len(turler)] == "gercek_veri" else "ILLUSTRATION (NASA)") for i in range(n)]}


def test_iyi_plan_gecer():
    satirlar, hatalar, uyarilar, atlandi = den.denetle(iyi_plan(), AYAR, None)
    assert not atlandi and hatalar == [] and len(satirlar) == 24


def test_eski_plan_atlanir():
    plan = {"scenes": [{"id": 1, "duration_s": 6}, {"id": 2, "duration_s": 6}]}
    assert den.denetle(plan, AYAR, None)[3] is True


def test_art_arda_ayni_tur_hata():
    plan = iyi_plan(6)
    plan["scenes"][3]["tur"] = plan["scenes"][2]["tur"]
    hatalar = den.denetle(plan, AYAR, None)[1]
    assert any("art arda aynı tür" in h for h in hatalar)


def test_lisans_bos_ve_kosullu():
    plan = iyi_plan(6)
    plan["scenes"][0]["lisans"] = ""
    plan["scenes"][1]["lisans"] = "koşullu: ESA animasyonu"
    plan["scenes"][2]["lisans"] = "stok: Pexels"
    plan["scenes"][2]["lisans_kaniti"] = "https://www.pexels.com/license/ (kayıt 2026-12-12)"
    hatalar = den.denetle(plan, AYAR, None)[1]
    assert any("sahne 1: lisans alanı boş" in h for h in hatalar)
    assert any("sahne 2" in h and "lisans_kaniti" in h for h in hatalar)
    assert not any("sahne 3" in h and "lisans" in h for h in hatalar)  # kanıtı var


def test_capa_sayisi_ve_suresi():
    plan = {"scenes": [sahne(i + 1, "capa" if i % 2 == 0 else "diyagram", sure=5) for i in range(40)]}  # 20 çapa
    satirlar, hatalar, uyarilar, _ = den.denetle(plan, AYAR, None)
    assert any("çapa sahnesi var; uzun videoda en çok 5" in h for h in hatalar)
    kisa = {"scenes": [sahne(1, "capa", sure=12)] + [sahne(i + 2, "diyagram" if i % 2 == 0 else "gercek_veri", sure=6) for i in range(25)]}
    uyar = den.denetle(kisa, AYAR, None)[2]
    assert any("çapa 12 sn" in u for u in uyar) and any("1 çapa sahnesi" in u for u in uyar)


def test_mekanizma_progressive_build():
    plan = iyi_plan(6)
    for i, (s, ad) in enumerate(zip(plan["scenes"][:3], ["m"] * 3)):
        s.update({"tur": "diyagram", "mekanizma": ad, "diyagram_adim": i + 1})
    plan["scenes"][1]["tur"] = "gercek_veri"  # sürecin ortasında başka görüntüye kaçıldı
    plan["scenes"][1]["etiket"] = "REAL PHOTO"
    hatalar = den.denetle(plan, AYAR, None)[1]
    assert any("hepsi tur=diyagram olmalı" in h for h in hatalar)
    plan2 = iyi_plan(6)
    for i, s in enumerate(plan2["scenes"][:3]):
        s.update({"tur": ["diyagram", "gercek_veri", "diyagram"][i], "mekanizma": "m", "diyagram_adim": [1, 3, 2][i]})
    assert any("diyagram_adim" in h for h in den.denetle(plan2, AYAR, None)[1])


def test_ai_gorsel_kurallari():
    plan = iyi_plan(6)
    plan["scenes"][2].update({"ai_gorsel": True, "tur": "metafor", "etiket": "AI ILLUSTRATION", "bilimsel_dogruluk": "turuncu sis, 460 C"})
    hatalar = den.denetle(plan, AYAR, None)[1]
    assert any("gercek_arama.md yok" in h for h in hatalar)
    assert not any("sahne 3" in h and "bilimsel_dogruluk" in h for h in hatalar)
    # gercek_arama.md var ama bu sahne için yok
    assert any("gercek_arama.md bu sahne için" in h for h in den.denetle(plan, AYAR, "sahne 7: arandı")[1])
    assert not any("sahne 3" in h for h in den.denetle(plan, AYAR, "sahne 3: sorgular 'Venus surface' ... bulunamadı")[1])
    # etiket / doğruluk eksik, kanıt sahnesi
    plan["scenes"][2].update({"etiket": "ILLUSTRATION (x)", "bilimsel_dogruluk": "", "tur": "kanit_karti"})
    plan["scenes"][2]["ai_gorsel"] = True
    h2 = den.denetle(plan, AYAR, "sahne 3: x")[1]
    assert any("AI ILLUSTRATION" in h for h in h2) and any("bilimsel_dogruluk" in h for h in h2) and any("kanıt anında" in h for h in h2)


def test_ai_payi_uyarisi():
    plan = iyi_plan(8)
    for s in plan["scenes"][:4]:
        s.update({"ai_gorsel": True, "etiket": "AI ILLUSTRATION", "bilimsel_dogruluk": "uyumlu"})
    uyar = den.denetle(plan, AYAR, "sahne 1 2 3 4")[2]
    assert any("AI görsel payı" in u for u in uyar)


def test_calistir_dosyalari_yazar_ve_cikis_kodu(tmp_path):
    d = tmp_path / "bolum"
    d.mkdir()
    (d / "sahne_plani.json").write_text(json.dumps(iyi_plan(8)), encoding="utf-8")
    (d / "kurul_raporu.md").write_text("# Kurul raporu\n\nKarar: approved\n", encoding="utf-8")
    assert den.calistir(str(d), "x", AYAR) == 0
    assert (d / "gorsel_plan_tablosu.md").exists()
    rap = (d / "kurul_raporu.md").read_text(encoding="utf-8")
    assert "Karar: approved" in rap and "Eksik yok; plan onaylanabilir" in rap
    bozuk = iyi_plan(8)
    bozuk["scenes"][1]["lisans"] = ""
    (d / "sahne_plani.json").write_text(json.dumps(bozuk), encoding="utf-8")
    assert den.calistir(str(d), "x", AYAR) == 1
    rap = (d / "kurul_raporu.md").read_text(encoding="utf-8")
    assert "ONAY VERİLMEZ" in rap and rap.count("## Görsel plan denetimi (E)") == 1  # bölüm değiştirilir, çoğalmaz


def test_luma_yontem_uyarilari_bloklamaz():
    luma = _load("kurul_luma")
    st = {"kare_sayisi": 10, "tek_ton_sn": 8, "tek_ton_en_uzun": 8, "adim_s": 2, "luma_ort": 50.0}
    m = luma.yontem_uyarilari(40.0, st)
    assert len(m) == 3  # ilk kare, tek ton payı, ortalama (en uzun dizi 16 sn < 30 -> uyarı yok)
    assert any("ilk kare" in x for x in m) and any("tek tonlu" in x for x in m) and any("ortalama" in x for x in m)
    st2 = dict(st, tek_ton_en_uzun=20)  # 40 sn
    assert any("en uzun tek ton dizisi 40" in x for x in luma.yontem_uyarilari(120.0, st2))
    assert luma.yontem_uyarilari(120.0, {"kare_sayisi": 10, "tek_ton_sn": 1, "tek_ton_en_uzun": 1, "adim_s": 2, "luma_ort": 120.0}) == []


def _tursuz_klasor(tmp_path):
    import json
    plan = {"scenes": [{"id": 1, "text": "x"}]}
    (tmp_path / "sahne_plani.json").write_text(json.dumps(plan), encoding="utf-8")
    return str(tmp_path)


def test_tursuz_plan_yeni_bolumde_hata(tmp_path):
    kl = _tursuz_klasor(tmp_path)
    assert den.calistir(kl, "2026-12-12-yeni-konu", AYAR) == 1
    assert den.calistir(kl, "2027-01-03-baska", AYAR) == 1


def test_tursuz_plan_eski_bolumde_atlanir(tmp_path):
    kl = _tursuz_klasor(tmp_path)
    assert den.calistir(kl, "2026-12-07-eski", AYAR) == 0
    assert den.calistir(kl, "2026-12-01-venus", AYAR) == 0


def _kisa(n=1):
    def g(i, tur, d, asset, etiket="REAL PHOTO", **kw):
        x = {"id": i, "scene": 1, "t0": 0, "t1": d, "duration_s": d, "tur": tur, "kaynak": "NASA/JPL PIA26729", "lisans": "NASA kamu malı",
             "etiket": etiket, "gorsel_olay": ["zoom"], "asset": asset}
        x.update(kw)
        return x
    gp = [g(1, "capa", 2.5, "a.mp4", "REAL FOOTAGE"), g(2, "gercek_veri", 2.5, "b.jpg"), g(3, "misyon", 4.0, "c.jpg"), g(4, "gercek_veri", 4.0, "d.jpg")]
    link = "https://www.youtube.com/watch?v=AFxgS--TBPo"
    return {"shorts": [{"n": n, "hook": {"text": "A FLOOR OF TILES"}, "first_sentence": "On Mars.", "description": link, "pinned_comment": link,
                         "loop_closing": "x", "gorsel_plan": gp}]}


def test_shorts_plani_gecerli():
    _, h, _ = den.denetle_shorts(_kisa(), AYAR)
    assert h == []


def test_shorts_plani_hatalari():
    sp = _kisa()
    sp["shorts"][0]["gorsel_plan"][0]["asset"] = "a.jpg"            # ilk adım klip değil
    sp["shorts"][0]["gorsel_plan"][3]["tur"] = "misyon"             # art arda aynı tür
    sp["shorts"][0]["gorsel_plan"][2]["duration_s"] = 7             # 5.5 sn üstü
    sp["shorts"][0]["description"] = "yok"                          # bağlantı yok
    _, h, _ = den.denetle_shorts(sp, AYAR)
    s = " ".join(h)
    assert "hareketli gerçek klip" in s and "art arda aynı tür" in s and "7 sn" in s and "bağlantısı yok" in s


def test_shorts_min_adim_suresi_anlatiya_bagli():
    sp = _kisa()
    gp = sp["shorts"][0]["gorsel_plan"]
    gp[2]["duration_s"] = 2.6                                   # anlatısı uzun bir sahnede 2.6 sn: hata
    gp[2]["sahne_anlati_s"] = 5.0
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert any("2.6 sn < 3 sn" in x for x in h)
    gp[2]["sahne_anlati_s"] = 2.4                               # anlatısı <= 3 sn olan sahne: 2.5 sn yeter
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert not any("adım 3" in x for x in h)
    gp[1]["duration_s"] = 3.4                                   # kancadan sonraki gerçek fotoğraf en çok 3 sn
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert any("2.5-3 sn" in x for x in h)


def test_shorts_model_etiketi_zorunlu():
    sp = _kisa()
    gp = sp["shorts"][0]["gorsel_plan"]
    gp[2].update({"etiket": "ILLUSTRATION (MODEL OF AN ANCIENT LAKE)", "kaynak_turu": "model"})
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert any("ekran etiketi" in x and "boş" in x for x in h)
    gp[2]["ekran_etiketi"] = "ILLUSTRATION (MODEL OF AN ANCIENT LAKE)"
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert not any("ekran etiketi" in x for x in h)


def test_shorts_kart_tasmasi():
    sp = _kisa()
    sp["shorts"][0]["visual_beats"] = [{"scene": 1, "beats": [{"t0": 0, "t1": 3, "card": {"hero": "THOUSANDS", "title": "x"}}]}]
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert not any("taşma" in x for x in h)                     # hero küçülür ve sığar
    sp["shorts"][0]["visual_beats"][0]["beats"][0]["card"] = {"title": "Supercalifragilisticexpialidocious" * 2}
    _, h, _ = den.denetle_shorts(sp, AYAR)
    assert any("taşma" in x for x in h)


def test_shorts_real_photo_etiketi_yeni_bolumde_zorunlu():
    sp = _kisa()
    _, h, _ = den.denetle_shorts(sp, AYAR, "2026-12-12-yeni")
    assert any("real_photo_label" in x for x in h)
    _, h, _ = den.denetle_shorts(sp, AYAR, "2026-12-07-eski")
    assert not any("real_photo_label" in x for x in h)
