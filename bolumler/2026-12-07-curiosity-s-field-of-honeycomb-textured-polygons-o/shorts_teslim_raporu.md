# Bölüm 8 Shorts — render raporu

Her Short bir kez render edildi (Remotion `RebelShort`, 1080x1920, 30 fps) ve 2-geçişli x264 (6 Mbps, AAC 192k) ile sıkıştırıldı.
mp4'ler git'e girmez; teslim dalı: `teslim/shorts-08` (dosyalar `bolumler/<kod>/shorts/short_N.mp4`).

| Short | Süre | İlk cümle (kelime) | Luma ilk kare / ort / p10 | Boyut | SSIM (sıkıştırma/render) | Uyarılar |
|---|---|---|---|---|---|---|
| 4 | 43.00 sn | "Four suspects, one crime scene." (5) | 133.7 / 120.4 / 84.7 | 33.3 MB | 0.9856 | E-h tek ton %70 |
| 1 | 44.40 sn | "Picture a floor of tiles running to the horizon." (9, yeni TTS) | 146.1 / 114.3 / 80.5 | 34.5 MB | 0.9804 | E-h tek ton %59 |
| 2 | 44.63 sn | "The team expected this patch to be smooth, plain rock." (10) | 93.3 / 101.1 / 49.9 | 34.5 MB | 0.9845 | E-h ilk kare 93.3 < 100 (yöntem uyarısı, eşik 52'nin üstünde); tek ton %56 |
| 3 | 39.17 sn | "So what could crack a whole hillside into tiles?" (9) | 169.0 / 110.8 / 73.6 | 30.3 MB | 0.9857 | E-h tek ton %59 |
| 5 | 42.07 sn | "I searched. There is no paper on this yet." (9, yeni TTS) | 115.1 / 115.6 / 89.2 | 32.6 MB | 0.9847 | yok |

`kurul_luma` (Short eşikleri: ilk kare 52, ort 60, p10 25, cam gibi kare kontrolü): 5/5 GEÇTİ; ardışık iki başarısızlık yok.
Süre kararları: Short 3 = sahne 20-27 (39.2 sn, cümle sınırında kesildi, döngü bozulmadı); Short 5 = 42.07 sn (hedef 42; 0.07 sn üstü, sahne 55-56 çıkarıldı); Short 1 sahne 7 çıkarıldı (48.7 → 44.4 sn).

## Yeni TTS cümleleri (aynı Kokoro ayarı: bm_lewis, hız 0.9, en-gb, cümle arası 0.35 sn, -14 LUFS zinciri)
- Short 1, sahne 101: "Picture a floor of tiles running to the horizon." — 9 kelime, 3.35 sn konuşma (+0.35 sn boşluk). Sentez başarılı; yedek plan (sahne 1'den başlamak) kullanılmadı.
- Short 5, sahne 102: "I searched. There is no paper on this yet." — 9 kelime, 3.42 sn konuşma (+0.35 sn). Sahne 55 ve 56 çıkarıldı (56 açılışı tekrarlıyordu); sahne 57 ile devam, kapanış ("Maybe it was several at once.") açılışa döner.
- Açılış cümleleri sonraki sahneyle tek "birleşik sahne" olarak (1003, 1020, 1057) kaydedilir ki kanca klibi + 2.5-3 sn gerçek fotoğraf cümle sınırını aşabilsin.

## Açılış (ilk 2-3 sn) ve ekran etiketleri
Her Short ilk karede hareketli GERÇEK klip + kanca yazısı + kaynak etiketi; 2.5-3 sn sonra gerçek karo fotoğrafı:
S1 PIA26729, S2 msl_4932_mcam_b, S3 msl_4745_mahli, S4 PIA26729, S5 PIA26730 (Miraflores). Aynı fotoğraf art arda gelmez (plan oluşturucu bunu doğrular).
Etiketler (kare 0'dan itibaren, kanca yazısının altında): "REAL FOOTAGE · GALE CRATER (NOT THE TILE FIELD)"; Short 2'de "REAL FOOTAGE · CURIOSITY 2021 (NOT THE TILE FIELD)". Kendi kartlarımız planda "ILLUSTRATION" olarak işaretli.

## Gevşetilen kural (açıkça)
`kanal/ogrenilenler.md` C-h ve `gorsel-denetim --shorts`: görsel 3-5.5 sn. İstisnalar: (1) hareketli kanca klibi 2.0-3.0 sn ve ardından gelen REAL PHOTO 2.5-3.0 sn; (2) anlatısı en çok 3.0 sn olan sahnede tek görsel en az 2.5 sn (planda `sahne_anlati_s`). Diğer her adım en az 3.0 sn; uzun anlatılı sahnede 2.5 sn'lik adım hatadır. Ayrıca üst sınır denetiminde 0.05 sn yuvarlama payı var (5.51 sn'lik sahne 62 için). Eşikler (luma vb.) gevşetilmedi.

## Hazırlanan eksik dosyalar (yerel, git dışı)
- 65 sahne sesi bu ortamda yeniden üretildi (bm_lewis x0.9, 322.4 sn); 18 eksik kaynak indirildi (kurul indir; scene_003/007/057 klipleri dahil), kırpmalar uygulandı.
- Kanca/ara klipler `tools/kurul_hook_klip.py` ile kaynak videodan kesildi ve `kurul_kenar` ile siyah kenarsız hale getirildi (siyah piksel → 0): scene_003, scene_007, scene_057 pencereleri ve SVS 31343 PIA26552 (1080p, 73 855 131 B = sunucu Content-Length ile doğrulandı) pencereleri 20 sn, 40 sn, 50 sn.
- Ekran kartları/etiketleri `RebelShort.tsx` içinde (beat `label`/`card`); araçlar: `kurul_hook_tts.py`, `kurul_hook_klip.py`, `kurul_render_props.py --production`.

## Kontak şeritleri
`kontak_shorts/short_N_ilk6sn.jpg` (ilk 6 sn, 0.5 sn adım) ve `short_N_tum.jpg` (tüm Short, 3 sn adım).

---
# v2 — Short 2 ve 3 düzeltmesi (Short 1, 4, 5 yeniden render EDİLMEDİ)

Teslim dalı: `teslim/shorts-08-v2` (`teslim_shorts_08_v2/short_2.mp4`, `short_3.mp4`).

| Short | Süre | Luma ilk kare / ort / p10 | Boyut | SSIM | Uyarılar |
|---|---|---|---|---|---|
| 2 | 44.63 sn | 93.3 / 101.3 / 49.9 | 34.6 MB | 0.9847 | E-h: ilk kare 93.3 < 100 (bloklamaz, eşik 52 üstünde); tek ton %56 |
| 3 | 39.17 sn | 169.0 / 110.5 / 73.6 | 30.3 MB | 0.9857 | E-h: tek ton %59 |

Her biri bir kez render edildi; luma GEÇTİ, 2 geçişli x264 6 Mbps, ilk 6 sn (0.5 sn adım) ve tüm Short (3 sn adım) şeritleri `kontak_shorts/` altında yenilendi.

## Değişiklikler
1. **Sayı kartı taşması.** "THOUSANDS" 166 px'te ≈1016 px genişlikteydi, kart iç genişliği 772 px. Büyük yazı artık kartın iç genişliğine göre ölçülüp küçültülüyor (THOUSANDS → ~121 px, 734 px; 340 → 200 px, 362 px; BILLIONS → 172 px). `tools/kurul_kart_olcu.py` (Inter ölçümü): metin genişliği + dolgu/kenar <= kart genişliği, kart <= ekran − güvenli kenar (x 60..900, sağda 180 px). Kontrol hem render öncesi (`kurul_shorts.py`, taşarsa hata) hem `gorsel-denetim --shorts` içinde. Short 1'deki "340" kartı kontrol edildi: sığıyor (362 px / 772 px), taşma yok; Short 1 yeniden render edilmedi.
2. **Short 3 göl modeli** (PIA19080, ~16.3–20.1 sn): "ILLUSTRATION (MODEL OF AN ANCIENT LAKE)" etiketi kare 0'dan itibaren görüntü boyunca. Planda bu görüntü yanlışlıkla "REAL PHOTO (earlier Gale find)" idi; tür/etiket/kaynak düzeltildi. Aynı kuralla Short 2'deki sanatçı çizimi (PIA07242, ~15–18.5 sn) de "ILLUSTRATION (ARTIST CONCEPT)" etiketiyle işaretlendi (daha önce etiketsizdi).
   **Denetim kuralı:** `gorsel-denetim --shorts`: kaynak türü model/CGI/animasyon/illüstrasyon ise `ekran_etiketi` boş olamaz (hata) ve "ILLUSTRATION (...)" biçiminde olmalı. Kural metni `kanal/ogrenilenler.md` C-h'ye yazıldı. Short 1, 4, 5 planları bu kontrolden geçiyor.
3. **Short 4 "OUR DIAGRAM" → "OUR LIST"**: yalnızca plan (kart başlıkları + tablo etiketi) güncellendi; short_4.mp4 yeniden render edilmedi, yayındaki video eski başlıkla. Short 5'te de düz liste kartı ("OUR DIAGRAM") var; sizin talimatınızla dokunulmadı, sonraki render'da değiştirilmeli.
4. **REAL PHOTO etiketi (sonraki Shorts için):** `shorts_plani.json` → `real_photo_label: true` ile `kurul_shorts.py` etiketi "REAL PHOTO" olan fotoğraf adımlarına okunabilir kısa etiket ekler; bölüm kodu >= 2026-12-12 olan planlarda denetim bunu zorunlu tutar. Bölüm 8 muaf; bu render'a eklenmedi.

Testler: 44 geçti (yeni: model etiketi, kart taşması, REAL PHOTO zorunluluğu).
