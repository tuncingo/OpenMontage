# Görsel Kurulu Raporu — 2026-12-22-nasa-s-roman-space-telescope-first-images-7-dec-20

**Sahne:** 85 · **Tahmini süre:** 9 dk 43 sn
**Görsel kaynağı (85 sahne):**

| Tür | Sahne | Sahne numaraları / not |
|---|---|---|
| NASA klibi | 16 | 5, 7, 15, 20, 22, 30, 34, 36, 49, 53, 54, 61, 65, 72, 83, 84 |
| Fotoğraf (durağan) | 18 | 1, 3, 6, 9, 12, 14, 21, 23, 25, 26, 31, 41, 44, 51, 69, 75, 78, 85 |
| Kendi kart, sayaç ve diyagramımız | 51 | Roman kırpımı zeminli, bizim çizdiğimiz animasyon |
| AI görsel | 0 | |
| Boş | 0 | |

Notlar:
- `production.json` içinde 67 sahne "video" görünür: 16 NASA klibi + 51 kendi grafiğimiz (grafikler hazır mp4 olarak `assets/` içinde).
- Karışık sahneler: 5, 7, 61, 65, 72, 84 kısa animasyondan sonra mozaik fotoğrafına geçer; 49 simülasyondan sonra kendi diyagramımıza geçer (NASA klibi sayıldı). 29 LMC klibi kareleri, 35 ise 8. saniyeden sonra koronagraf filmi içerir (kendi grafiğimiz sayıldı).
- 21 (yedi görüntülük ızgara) ve 31 (baskı kompozisyonu) NASA görüntülerinden bizim dizdiğimiz durağan karelerdir.
- Bu özet elle güncellendi; `kurul.py paketle` yeniden çalıştırılırsa üzerine yazılır.
**Müzik:** kanal/muzik/long_voyage_to_outer_space.mp3

## Yönetmen notu
Ana fikir: tek resimden filme. Açılış ve bölüm kapıları Roman galaksi merkezi mozaiğinin farklı parlak kırpımlarıdır (çapa, 5 kez). Gizli nesneler yalnızca NASA CI Lab animasyonlarında ve kendi diyagramlarımızda görünür; gerçek veriye hiçbir parlama ya da nesne çizilmez. Mekanizma (geçiş, mikromercek, başıboş gezegen) tek sabit yerleşimli diyagramdır (6 adım, sahne 55-66); adımlar arasına aynı süreci anlatan kart, sayaç, benzetme ve animasyon girer. Koyu görseller (LMC, Abell 3128, koronagraf, Fornax A) kısa tutulur, parlak Carina/Orion kırpımları ve grafiklerle dönüşümlü; karartma yok. 8 sn'den uzun sahnelerde gorsel_olay vardır; her en geç 6 sn'de görüntü değişir. SVS 20315 kesmeleri en çok 3 sn (klibin 4.5-7.5 sn'si), sessiz. LMC klibinde yalnızca yazısız sağ panel, bülten kredisiyle. Yapay görüntü yok: ai_prompt alanları bilerek boş. Açık noktalar: Roman tur videoları ve SVS 14452 izlenmedi (yazı, logo, yüz denetimi gerekir; sorun varsa aynı görüntünün fotoğraf kırpımı ya da kendi diyagramımız); gerçek hareketli malzeme az olduğu için video oranı yarının altında, hareket kırpım, zoom ve adım adım grafikle sağlanır. Yayından önce STScI telif sayfası bir kez açılıp kontrol edilmeli.

## Grafiker notu
Sayaç, kart, diyagram, ölçek ve benzetme sahnelerine (2, 4, 8, diyagram ve kart sahneleri) overlay konmadı; metinleri ayrı çizim dosyasında olmalı, sahne 49'un 4.5 sn sonrasındaki CHOSEN SLICES yazısı da oraya aittir. Sahne 74'te overlay NO NEW PLANET ANNOUNCED var; çizim dosyası aynı cümleyi boş yuva etiketi olarak tekrarlamamalı. Zorunlu etiketler 0. saniyede tam opak görünmeli (solarak girmemeli); sahne 1'deki 300,000,000+ STARS da kare 0'da tam opak olmalı. Etiketler alt üçte birde, sağ alttaki kaynak satırıyla çakışmayacak şekilde yerleştirilmeli. Yazıların arkasında yalnızca yerel yumuşak gölge; kare karartılmaz. Sahne 14'te filtre kodları senaryoda olmadığı için yazılmadı; renk çipleri çizilecekse kod rakamı kullanılmamalı. Sahne 53'te planın TODAY: A STILL IMAGE ipucu senaryoda karşılığı olmadığı için kullanılmadı. Sayı kapağı: strateji.json'daki CAPTURED IN 9 HOURS rakamı script.md'de olmadığı için ~7,500 LIGHT-YEARS ile değiştirildi (aynı Carina görseli). Onaylı kapakta turuncu #FF6A00 kullanıldı (ogrenilenler.md A8 ve onaylı konsept). Üç kapağın ana görselleri farklı. Süreler plan sürelerine göredir; seslendirme sonrası sahne süresi değişirse out_s değerleri ve 49, 61, 65, 72 numaralı sahnelerin kesme anları yeniden kontrol edilmeli.

## Thumbnail
"SOMETHING HIDES HERE" — 1280x720. Onaylı kapak: Roman galaksi merkezi mozaiği (STScI-01M91239P2E7R443PXVB8R7Y3H), tam parlaklık. Üstte mavi-gri yıldız alanı kadrajda kalır, turuncu çekirdek ortanın biraz sağında, koyu toz şeridi görünür, pürüzlü siyah kenarlar kırpılır. Sol üçte birde üç satır büyük harf: SOMETHING (beyaz), HIDES (turuncu), HERE (beyaz). Yalnızca yazının arkasında yumuşak gölge. Ok, daire, sahte kara delik, logo yok.

Arka plan promptu: Not for AI generation. Upload the real Roman galactic center mosaic STScI-01M91239P2E7R443PXVB8R7Y3H as a 16:9 crop: blue-grey star field at the top, orange core slightly right of center, one dark dust lane, jagged black borders removed, full brightness, grade at most +15 percent, calm left third for type, no added objects, no text.

## Zayıf eşleşmeler (uyum < 6)
- Sahne 6 (5/10): Yoğun yıldız alanı içeren mavi kırpım; sahne 1 ve 2'den farklı, ancak sakin ve tek tonlu.
- Sahne 8 (5/10): Turuncu-kahverengi sıkı kırpım, sabit bir fotoğraf kartı olarak kullanılabilir; parlaklık orta.
- Sahne 27 (5/10): Sayaç için LMC'nin yoğun ve mor-turuncu kırpımı seçildi; gerçek görsel koyu olduğu için sayı parlak görünmeyecek.
- Sahne 28 (4/10): Sade koyu LMC yıldız alanı, parlak yıldız ikonu diyagramı için arka plan olarak kullanılabilir.
- Sahne 29 (5/10): Sönük mor kümeli LMC kırpımı, kanıt kartının altında flipbook sıralaması için uygun.
- Sahne 38 (4/10): Koronagraf kalıntı ışık diski sahnenin konusu olduğu için en büyük ve en net disk karesi seçildi.
- Sahne 41 (5/10): Fornax A'nın parlak çekirdeği ve yakın galaksileri doğrudan gösterir; sahne ismiyle uyumlu.
- Sahne 42 (5/10): Parlak mavi-turuncu bulutsu ve yıldız kümesi, zaman sayacı sahnesinde canlı bir zemin oluşturur.
- Sahne 43 (5/10): Üst sol küçük galaksi ve iki galaksili gri Fornax kırpımı; patlayan yıldız ikonlarının arkasında kullanılabilir.
- Sahne 44 (5/10): Küçük yoldaş galaksi (NGC 1317 yoldaşı) ve parlak yıldızlar anlatımla uyumlu bir Fornax kırpımıdır.
- Sahne 46 (5/10): Mozaiğin kalabalık yıldız alanı (mw kırpım 4) anket başlık kartı altında kullanılabilir, ancak tonu koyu ve kahverengi ağırlıklı.
- Sahne 48 (5/10): Galaktik merkez parlaklığı (mw kırpım 5) 12 dakikalık kutu şemasının odağı olarak uygun ama turuncu ağırlıklı ve tek tonlu.
- Sahne 51 (5/10): Mavi yıldız alanı ve sol altta toz (mw kırpım 3) kısa bir geçiş için kabul edilebilir, ancak net bir çekirdek yok.
- Sahne 60 (5/10): Roman Orion kırpımı parlak ve keskin; mikromercek diyagramı bu fotoğrafın üzerine çizilebilir ama fotoğrafın kendisi diyagram değil.
- Sahne 64 (5/10): Orion kırpımı 5 koyu mavi alanda iki parlak yıldız ve turuncu bulutla yalnız gezegen konseptine uygun, renkli bir zemin.
- Sahne 66 (5/10): Orion kırpımı 3 turuncu bulutlar ve sol alttaki parlak yıldız ile yükselişin sinyal olarak vurgulanmasına uygun.
- Sahne 69 (4/10): Samanyolu kırpımı 4 yıldız alanı ve toz bulutlarıyla uygun, ancak 'parlak kalabalık yıldız' için tonu koyu.
- Sahne 73 (4/10): Orion kırpımı 2 sakin ve yatay bir alan sunuyor; BEKLENTİ ve TESPİT kartı için boş bir zemin olarak kullanılabilir.

## Render için
`production.json` + `assets/` render hattına hazır. `schematic` alanı dolu sahneler kod ile çizilen şematik grafiktir (kanal stil rehberi: zemin #05070C, teal #62C2CF, amber #D9A25B, Inter, etiket ≥36px, hafif hareketli kozmik doku); `ai_prompt` alanı dolu (eski biçim) sahneler için görseli ücretsiz araçlarınla üret.
Açıklamaya `credits.txt` içeriğini ekle.
