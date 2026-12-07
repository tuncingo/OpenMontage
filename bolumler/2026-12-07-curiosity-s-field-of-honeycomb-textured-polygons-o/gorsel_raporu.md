# Görsel Kurulu Raporu — 2026-12-07-curiosity-s-field-of-honeycomb-textured-polygons-o

**Sahne:** 50 · **Tahmini süre:** 5 dk 54 sn
**Görsel kaynağı:** 50 NASA/SVS arşivi (6 video klibi, 44 fotoğraf) · 0 sahne şematik grafikle çizilecek · 0 sahne AI promptlu (eski) · 0 sahne BOŞ
**Müzik:** kanal/muzik/long_voyage_to_outer_space.mp3

## Yönetmen notu
Bölüm, Curiosity'nin Gale kraterinde bulduğu 'bal peteği' çokgen tarlasını parlak, keskin ve çeşitli GERÇEK NASA/ESA görselleriyle anlatır; hiçbir sahne karartılmaz, yapay zeka görseli kullanılmaz. Açılış PIA26729'un en parlak Mastcam kesiti (kare 0 parlak). İkinci kanca yaklaşık 48-54 sn: yeni video klip, sonra Mars Express renkli görüntüsünden (uzaktan pürüzsüz görünüm, çokgenleri göstermediği etiketlenir) MAHLI yakın çekimine kesme. Üst üste en fazla iki turuncu-kahverengi Gale karesi gelir; aralara videolar, Mars Express/Perseverance renkli görüntüler, Dünya benzetmeleri (çamur çatlağı ve permafrost, 'EARTH' etiketli), HiRISE kutup çokgenleri (farklı tür, etiketli) girer. Dört mekanizma şeması parlak, renkli ve 'Illustration' etiketli bir grafik sahnedir. Görüntüsü doğrulanamayan sahnelerde fallback_query ile başka gerçek NASA görseli seçilir. Ses 'Pontours' (Pon-TOOR) ve 'Miraflores' (Mee-rah-FLOR-ess) için gerekirse TTS yazımı düzeltilir.

## Grafiker notu
Tum fotograflar tam parlaklikta; yalnizca metin kutularinin arkasinda yerel yumusak golge kullanilir, hicbir sahne karartilmaz. Ilk kare (sahne 1) acik ve keskin, baslik ilk karede tam opak. Zorunlu etiketler uygulandi: sahne 21 EARTH | MARS (dikkat: secici notu secili Earth Observatory gorselinde Mars'in ustte, Arktik'in altta oldugunu soyluyor; render oncesi yerlesim kontrol edilip etiketler gercek konuma gore yerlestirilmeli, sol-sag degilse ust-alt kullanilmali), sahne 15 ve 16 GALE CRATER, MARS, sahne 22 ve 23 'DIFFERENT TYPE: NOT THESE TILES' ile 'METRE-SCALE POLYGONS' iki ayri etiket (6 sozcuk siniri nedeniyle bolundu; birlikte istenen cumleyi verir), sahne 4, 6, 10, 25 ILLUSTRATION, sahne 8 CONTEXT: DISTANT VIEW, NOT THE POLYGONS (7 sozcuk; tek satir etiket, 6 sozcuk kurali asildigi icin gerekirse 'CONTEXT: NOT THE POLYGONS' kisaltilabilir), sahne 7 ve 39 MAP. Sahne 17 icin etiket konmadi: secici gorselin Pontours olmadigini belirtti. Sahne 18 SIMULATED VIEW (JPL simulasyonu). Sahne 30 ChemCam goruntusu siyah-beyaz/diyagram olabilir, 'RIDGES VS CENTRES' ince etiket. Kanit sayaci yalnizca evidence_update true olan sahnelerde (3, 8, 15, 20, 29, 39); son kayit ve sahne 42 etiketi 'hakemli makale yok' durustlugunu korur. Sahne 4, 6, 25 'Illustration' sahneleri gercek fotografin ustune parlak, kalin cizgili (koyu hale) kodla cizilir. Kapaklar 4 SUSPECTS, WHAT CRACKED IT?, MARTIAN HONEYCOMB; 'solved', 'largest ever' veya yasam ima eden sey yok. | Board fix: scene 21 image has Mars on top, Earth below, so labels MARS (top) and EARTH (bottom). Scene 15 is Old Soaker (Gale); scene 17 Pontours (Gale).

## Thumbnail
"A FLOOR OF TILES" — Tek odak: PIA26729 panoramasindan en parlak, en keskin poligon zemini ufka dogru uzanir; Miraflores buttesi ortada kucuk. Baslik ust yarida buyuk beyaz buyuk harflerle, 'TILES' turuncu #FF6A00. Tek ince turkuaz ok bir karoyu gosterir. Gorsel karartilmaz; yalnizca yazinin arkasinda yerel yumusak golge. 'Largest ever', 'solved' veya yasam ima eden hicbir sey yok.

Arka plan promptu: Real Curiosity Mastcam style ground-level view of a vast field of small honeycomb-patterned polygonal rock tiles in orange-tan tones stretching to the horizon, a small sand-capped butte far in the middle distance, bright daylight, high contrast, crisp texture, foreground tiles in sharp focus, clear pale sky, no text, no logos, no spacecraft, no people

## Zayıf eşleşmeler (uyum < 6)
- Sahne 7 (4/10): Hareketli bir Mars uçuşu klibi yok; PIA23179 yol haritası 3D görüntüsü en az kötü aday ama tek tonlu sepya ve bir fotoğraf olarak kullanılacak.
- Sahne 10 (5/10): Mars Reconnaissance Orbiter klibi yok; PIA07242 yörünge sanatçı çizimi Mars yüzeyi ve kutup buzlarıyla konuya en yakın seçenek, fotoğraf yedeği olarak kullanılacak.
- Sahne 13 (4/10): Curiosity'nin Mount Sharp yolundaki kayaç alanını gösteren gerçek bir panorama; güzergah haritası ya da video adayı olmadığı için en az alakasız seçenek bu.
- Sahne 29 (5/10): ChemCam bor ölçümünün yüksek çözünürlüklü kaya görüntüsü (PIA21251) kanıt anlatımına uyuyor; alet fotoğrafı değil.
- Sahne 30 (5/10): ChemCam lazer-plazma diyagramı (PIA15103) gerçek Mars zemini üzerinde, lazerle kaya analizini açıklıyor; bağlantı kuruyor ama fotoğraf değil.
- Sahne 39 (4/10): Video adayları uygun değil (biri Mars değil, biri 960x540, biri siyah-beyaz); yolu gösteren harita tek sepya ton ama konuyla ilgili.

## Render için
`production.json` + `assets/` render hattına hazır. `schematic` alanı dolu sahneler kod ile çizilen şematik grafiktir (kanal stil rehberi: zemin #05070C, teal #62C2CF, amber #D9A25B, Inter, etiket ≥36px, hafif hareketli kozmik doku); `ai_prompt` alanı dolu (eski biçim) sahneler için görseli ücretsiz araçlarınla üret.
Açıklamaya `credits.txt` içeriğini ekle.
