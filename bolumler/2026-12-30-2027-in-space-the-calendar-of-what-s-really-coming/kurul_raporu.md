# Kurul Raporu — 2027 in Space: the calendar of what's really coming (fixed dates vs. official targets vs. "may slip")

**Durum:** ✅ ONAYLANDI — kurul yayına hazır buldu
**Bölüm kodu:** `2026-12-30-2027-in-space-the-calendar-of-what-s-really-coming`
**Taslak turu:** 4 · **Son ortalama:** 8.4/10

## Tur geçmişi
| Tur | Ortalama | En düşük | Kritik sorun | Karar |
|---|---|---|---|---|
| 1 | 7.5 | 6.5 | 0 | approved |
| 2 | 7.27 | 6.8 | 0 | needs_human |
| 4 | 8.4 | 7.7 | 0 | approved |

## Son tur hakem notları
### Doğrulayıcı — 9.0/10
Yeni girişteki tüm sayı, tarih ve görev bilgileri açılan birincil NASA sayfalarıyla doğrulandı ve onaylanmış gövdeyle çelişki yok. Kalan sorunlar kaynak gösterimi ve küçük ifade ayrıntıları.

İddialar: 9 doğrulandı · 0 tartışmalı · 0 kaynaksız
- **minor** — "Five shuttles, a hundred and thirty-five missions, helping build the space station. [S71]"
  - Sorun: S71 135 görevi ve ISS'i destekliyor, beş aracı adıyla sayıyor ama "five" sözcüğünü kullanmıyor. "Five shuttles" ifadesi açıkça S73'te geçiyor. Araştırma notundaki S71 özeti ("fleet of five") bu yüzden birebir değil.
  - Öneri: Cite [S71][S73] for this sentence.
- **minor** — "S74. https://www.nasa.gov/news-release/nasa-welcomes-record-setting-artemis-ii-moonfarers-back-to-earth/"
  - Sorun: Ekrana yazılacak "8 JUL 2011" tarihi için senaryonun kaynak listesinde kaynak yok. S71-S74 bu tarihi göstermek üzere alıntılanmamış; araştırmadaki S75 listeye alınmamış ve bu oturumda açılamadı.
  - Öneri: Add to the script's Sources list: https://www.nasa.gov/news-release/nasas-final-space-shuttle-mission-begins-with-atlantis-launch/ (and S75 if it is the clip actually used).
- **minor** — "helping build the space station."
  - Sorun: Hangi istasyon olduğu söylenmiyor. Mekikler Mir'e de kenetlendi; inşasına yardım ettikleri Uluslararası Uzay İstasyonu.
  - Öneri: Say "helping build the International Space Station", or show "INTERNATIONAL SPACE STATION" on screen if timing does not allow it.
- **minor** — "ABOUT 10 DAYS"
  - Sorun: Desteksiz değil, ancak NASA metni "nearly 10-day" diyor; 1 Nisan fırlatma ve 10 Nisan iniş arası 9 günü biraz geçiyor.
  - Öneri: Optionally use "NEARLY 10 DAYS" on screen.

### Şüpheci Hakem — 8.5/10
Yeni giriş ölçülü, abartısız ve vaatten önce 22 kelimeyle sınırın içinde; metnin geri kalanı belirsizlikleri dürüstçe aktarıyor. Yayını engelleyen bir sorun yok, ancak mekik cümlesi 135 görevin tamamı istasyon inşası içinmiş gibi duyuluyor ve kolayca düzeltilebilir.
- **minor** — "Five shuttles, a hundred and thirty-five missions, helping build the space station. [S71]"
  - Sorun: Cümle yapısı, beş mekiğin ve 135 görevin tümünün istasyonun inşasına katıldığını düşündürüyor. Oysa görevlerin çoğu istasyonla ilgili değildi; Challenger ise inşa başlamadan yıllar önce kaybedilmişti (genel bilgi, S71'den alıntı değil). Rakamlar doğru, aralarındaki bağ yanıltıcı.
  - Öneri: "Five shuttles flew a hundred and thirty-five missions, some building the space station. [S71]" This keeps the opening at 23 words before the promise (counting thirty-five as one word).
- **minor** — "[COLD OPEN: 0-4.5 s, real launch audio, no narration]"
  - Sorun: Kesin tarihler ekrana bırakılmış, ama metinde hiçbir ekran yazısı belirtilmemiş; S72 ve S73 de listede olup hiçbir yerde kullanılmıyor. Görüntü son fırlatma (2011) iken anlatım tüm programı özetliyor; etiket yoksa izleyici hangi uçuşu gördüğünü bilemez.
  - Öneri: Add explicit cues: [ON SCREEN: REAL - NASA archive, STS-135, July 8, 2011], [ON SCREEN: First launch April 12, 1981 [S72] / Final landing July 21, 2011 [S73]], [ON SCREEN: Artemis II, April 1-10, 2026 [S74]].
- **minor** — "So which dates in twenty twenty-seven are fixed, and which may slip?"
  - Sorun: 'So' bir sonuç bildiriyor, ama önceki iki cümleden takvim sorusu çıkmıyor; geçiş biraz zorlama. Ayrıca soru iki seçenekli, bölüm ise üç damga kullanıyor; bu, kısa sonra açıklandığı için kabul edilebilir.
  - Öneri: "Now for twenty twenty-seven: which dates are fixed, and which may slip?"
- **minor** — "One date will not move."
  - Sorun: Tek bir sabit tarih varmış gibi duyuluyor; oysa metin karşı konumları, Şubat tutulmalarını ve 7 Ağustos asteroit geçişini de sabit sayıyor.
  - Öneri: "The sky's dates will not move. On August second, along a narrow path from Spain to Somalia, the Moon will turn day to darkness, right on time. [S2]"
- **minor** — "But the European Space Agency has called it an easy target for binoculars. [S66]"
  - Sorun: Revizyon notu S66'nın doğrulandığını söylüyor, fakat S66, S67 ve S68 research.md'de hâlâ yok; dürbün iddiası orada hâlâ 'Not verified - do not use' listesinde. Kaynak izi kendi içinde çelişiyor. Seslendirme metninde değişiklik gerekmiyor.
  - Öneri: Add S66, S67 and S68 to research.md with the confirmed wording, and update the AN10 binocular row in the 'do not use' table.
- **minor** — "Another update is due by mid-January. [S13]"
  - Sorun: Yayın ocak ortasına kalırsa bu cümle eskir; kalkan sorusu o sırada yanıtlanmış olabilir.
  - Öneri: Recheck S13 on the day narration is recorded and again before publishing. If the update is out, replace the question with ESA's answer.

### Hikâye Editörü — 7.7/10
Yeni giriş kısa, vaat zamanında geliyor ve yaklaşık 50. saniyedeki Artemis ikinci kancası korunuyor; gövdede yeni bir engel yok. Ancak ilk anlatım cümlesi fiilsiz bir liste gibi duyuluyor ve ilk 15 saniyede 2027 videosu izlendiğini gösteren bir işaret yok; ikisi de kısa düzeltmelerle çözülür.
- **major** — "Five shuttles, a hundred and thirty-five missions, helping build the space station. [S71]"
  - Sorun: Anlatıcının ilk cümlesi tam cümle değil. Seslendirmede bir başlık listesi gibi duyulur, 'helping build' neye bağlandığı belli olmadan havada kalır ve fırlatma sesinden sonraki ilk söz zayıflar.
  - Öneri: Use full sentences, 22 words before the promise (limit 24): "Five shuttles flew a hundred and thirty-five missions and helped build the space station. [S71] Then Artemis Two flew people around the Moon. [S74]" Dropping 'and back' pays for the two added words, so the promise should not move (estimate: starts at about second 14-15; confirm on the voiced track). Send the new wording to the fact checker. If 'and back' must stay, the count is exactly 24: "Then Artemis Two took people around the Moon and back."
- **major** — "[COLD OPEN: 0-4.5 s, real launch audio, no narration]"
  - Sorun: Başlık 2027 takvimi vaat ediyor, izleyici ise yaklaşık 15. saniyeye kadar yalnızca 2011 mekiği ve geçmiş görevleri görüp duyuyor. 'Yanlış video mu, tarih belgeseli mi?' kopuşu en çok burada olur.
  - Öneri: Keep the audio clean, but put a large, fully opaque line on frame 0 over the bright launch picture: "2027: FIXED OR SLIPPING?" Keep it about 3 s, then keep the label 'REAL – NASA archive, 2011' on its own. Change the picture at the Artemis Two sentence (labelled April 2026) and again at the question (a 2027 visual), so the past visibly hands over to the future.
- **minor** — "So which dates in twenty twenty-seven are fixed, and which may slip? On August second, 2027, the Moon will hide the Sun"
  - Sorun: Birleşme yeri zayıf: sorunun ardından tutulmanın 'kesin' sınıfında olduğu söylenmiyor, yeni bir konuya atlanmış gibi duyuluyor. '2027' de arka arkaya iki kez okunuyor.
  - Öneri: Join them with the answer: "So which dates in twenty twenty-seven are fixed, and which may slip? One is already fixed. On August second, the Moon will hide the Sun, for more than six minutes at the best spot." The year goes on screen. These words come after the promise, so they do not count toward the 24; the cold open should still end under 24 s.
- **minor** — "Three stamps will help. Fixed: the sky decides."
  - Sorun: Giriş artık 'kesin mi, kayabilir mi' diye iki sınıf vaat ediyor, burada ise üçüncü bir sınıf (Target) çıkıyor. Uzman olmayan izleyici için küçük bir uyumsuzluk.
  - Öneri: "Between those two there is a third, so three stamps will help."
- **minor** — "So what happened at Mercury?"
  - Sorun: Merkür'den daha önce hiç söz edilmediği için 'So what happened' bir öncesi varmış gibi duyuluyor; hızlı turdaki tarihsiz maddelerden sonra geçiş ani (olası küçük kopma noktası).
  - Öneri: "Now to Mercury, where a spacecraft has just had a scare."

## Stratejist
**Önerilen başlık:** 2027 in Space: Which Dates Are Fixed, and Which May Slip

**Alternatifler:**
- 2027 in Space: Which Dates Are Fixed, and Which May Slip
- 2027 Space Calendar: Fixed Dates vs. Official Targets
- 2027: A 6-Minute Eclipse, but Not Total in the US

**Thumbnail:** "2027 DATES MAY SLIP" — Sol yarıda dev, kalın, beyaz '2027'; altında turuncu (#FF6A00) 'DATES MAY SLIP'. Sağda büyük ve parlak bir güneş koronası (NASA'nın 2024 tam tutulma fotoğrafı; 2027 görüntüsü olarak sunulmaz, açıklamada kredilenir). Zemin düz siyah değil, açık lacivertten teal'e (#22D3EE) geçiş; kırmızı yok. Altta ince teal takvim çizgisi ve bir işaret. İlk kare/kapak luma eşiği (en az 52) ölçülmeli.

**Özgünlük:** 7/10 · risk: **low**
Konu kalabalık: her yıl başında benzer listeler çıkıyor. Ayrışma noktası kesinlik ayrımı (Fixed / Target / May slip), ABD'den görünürlük notları, belirsizliklerin açıkça anlatılması ve tutulmayla açılıp tutulmayla kapanan yapı. Senaryo etiketleri her maddede sesli söylemiyor; bu yüzden etiketler ekranda her maddede aynı yerde ve okunur görünmeli, yine de her madde farklı görsel tiple işlenmeli ki şablon liste gibi durmasın. Kanalda yayınlanmış bölümlerle konu tekrarı yok; yalnızca Roman maddesi 22 Aralık klasörüyle kesişiyor, kısa tutuldu. YouTube'da 2027 önizleme videolarının sayısı ölçülmedi: önceki tek web araması haber ve takvim sayfaları döndürdü.

Benzediği: AP'nin 27-28 Aralık tarihli 2027 gök olayları haberi (ABC News, CTV ve yerel kanallar), Planetary Society 'Calendar of space events 2027', MIT Technology Review 'What's next in space for 2027', Yıl başı 'gelecek yıl uzayda neler var' liste videoları (genel tür)

**Yayın notları:** UZUN VİDEO: Salı 5 Ocak 2027, 19:00 TR = 11:00 ET = 08:00 PT = 16:00 İngiltere. Ofsetler: TR UTC+3, ET UTC-5, PT UTC-8, İngiltere UTC+0. Bu saat varsayımdır, kanal verisi değil; YouTube Studio'da zamanlayın ve veri oluşunca 'When your viewers are on YouTube' raporuna göre değiştirin. 31 Aralık ve 1 Ocak ABD/İngiltere tatili; o hafta yayın önerilmez. Senaryo 'ESA güncellemesi ocak ortasına kadar bekleniyor' dediği için yayın ocak ortasından sonraya kaymamalı; kayarsa BepiColombo bölümü güncellenmeli. NASA'nın Artemis III tanking testi yayını 6 Ocak 15:00 TR = 07:00 ET = 04:00 PT = 12:00 İngiltere olarak duyurulmuştu (tarih değişebilir; yayından önce kontrol edin). Senaryo testin sonucuna dair bir şey söylemiyor; önemli bir gelişme olursa sabit yorumda not edin.

SABİT YORUM (İngilizce): Which 2027 date do you expect to move first: Artemis III, BepiColombo's science phase, or something else, and why? Sources for the dates in this video are listed in the description.

SHORTS KESİM FİKİRLERİ (zamanlar kelime sayısından tahmin; kesin aralık sahne planından sonra; hedef 40-45 sn):
1) Tutulma, yaklaşık 00:00-00:25 (açılış; en güçlü iddia ilk cümlelerde, ama 40 sn altında) ya da 05:17-06:00 ('This one is fixed.' cümlesinden). 'NOT TOTAL IN THE US'. Koyu tutulma karesiyle değil parlak koronayla açılmalı.
2) Artemis III, yaklaşık 04:15-05:00 ('Here is the plan for Artemis III.' cümlesinden). 'ARTEMIS III: NO LANDING'.
3) Lucy, yaklaşık 07:12-07:55 ('NASA's Lucy has reached...' cümlesinden). Tarihler 'planned' olarak kalmalı.
4) Roman, yaklaşık 01:10-01:40. 'PLANETS BY THE THOUSAND'. Kısa kalır (yaklaşık 30 sn); 'Roman does its looking for us' köprüsü alınmamalı.
5) Mars ve Jüpiter karşıt konumu, yaklaşık 01:45-02:20 ('In February, you can look for yourself.' cümlesinden).

SHORTS TAKVİMİ (hepsi 20:00 TR = 12:00 ET = 09:00 PT = 17:00 İngiltere, varsayım): Tutulma Çarşamba 6 Ocak; Artemis III Cuma 8 Ocak (6 Ocak testinin sonucuna bakın, çelişen bir şey varsa erteleyin); Lucy Pazar 10 Ocak; Roman Salı 12 Ocak; Mars Salı 9 Şubat (Jüpiter karşıt konumundan 1, Mars'ınkinden 10 gün önce; Short iki tarihi de söylüyor).

İLK DAKİKALAR (kanal sahibinin isteği ve ogrenilenler F-c): açılış video ya da hareketli illüstrasyonla desteklenmeli; ilk 30 saniye yalnızca hareketli, 30-60 sn arasında yeni bir görsel olay (ikinci kanca) olmalı. Temsili her sahne ILLUSTRATION ya da 3D VISUALIZATION etiketi taşır.

KREDİ VE LİSANS (yayın engeli): Açıklamadaki CREDITS bölümü eksiktir; /gorsel-kurul sonrası credits.txt'de gerçekten kullanılan her koşullu malzeme (ESA CC BY-SA 3.0 IGO için kredi ve lisans bağlantısı, ESA Standard, JAXA, Rocket Lab, Advanced Space, Wikimedia, stok) eklenmeden video yayınlanmaz. Muhtemel satırlar: 'ESA', 'ESA/Proba-3/ASPIICS', 'ESA, acknowledgement ATG Europe', 'ESA/ATG Europe Medialab', 'James Rattray/Rocket Lab USA', 'Matt Bolliger/Advanced Space'. NASA ve Hubble kredileri kaynak sayfadaki gibi yazılır. Kullanılmayan malzemenin kredisi eklenmez. Açıklamadaki Wikipedia bağlantısı yalnızca metin kaynağıdır.

YAYINDAN ÖNCE: 'Far western viewers will likely miss it' (20 Şubat yarı gölge tutulması) senaryo notuna göre yerel ay doğuşu tablosuyla teyit edilmedi; teyit edilmesi iyi olur.

GÖRSEL DÜRÜSTLÜK: Gerçek görüntü REAL (2024 tutulması ve Artemis II görüntülerinde yıl yazılır), kendi grafiğimiz ILLUSTRATION ya da 3D VISUALIZATION (based on NASA data); ESA verisi kullanılan sahnede 'ESA data'. Yapay zeka görseli planlanmıyor, bu nedenle AI NOTES bölümü yok; AI görsel eklenirse AI NOTES eklenmeli. Gerçekçi görünen 3B ya da AI sahne kullanılırsa YouTube 'altered or synthetic content' ayarı Evet seçilmeli. 3B kullanılmazsa açıklamadaki 3D satırı silinmeli. Bölüm zamanları tahmindir; son renderdan sonra güncellenmeli.

### Açıklama

On August 2, 2027, the Moon is due to hide the Sun for more than 6 minutes at the best spot. It will not be total anywhere in the US.
A 2027 space calendar that separates fixed dates from agency targets and dates that may slip.

Roman, Jupiter and Mars at opposition, February's eclipses, Hera, Plato, BepiColombo, Artemis III (a docking test in Earth orbit, not a Moon landing), the August eclipse, asteroid 1999 AN10, Lucy, and the Mars arrivals. Dates are as published on December 30, 2026. Agency targets can change.

Eclipse safety: wear certified eclipse glasses whenever any bright part of the Sun is showing.

CHAPTERS
00:00 What is fixed in 2027, and what is not
01:10 Roman's planet hunt
01:40 February: Jupiter, Mars and two eclipses
02:45 Lightning round: Hera, Plato, Haven-1, Starship
03:25 BepiColombo at Mercury
04:15 Artemis III
05:15 The August 2 total solar eclipse
06:00 Asteroid 1999 AN10 passes Earth
07:10 Lucy visits the Trojan asteroids
08:15 Two missions bound for Mars
08:55 Your 2027, and the one date that will not move

SOURCES
Eclipses and eclipse safety
https://science.nasa.gov/eclipses/future-eclipses/
https://science.nasa.gov/moon/eclipses/
https://www.planetary.org/articles/20170920-guide-to-future-total-solar-eclipses
https://en.wikipedia.org/wiki/February_2027_lunar_eclipse
https://science.nasa.gov/eclipses/safety/
2027 calendar
https://www.planetary.org/articles/calendar-of-space-events-2027
Roman
https://www.nasa.gov/news-release/nasa-releases-first-images-from-nancy-grace-roman-space-telescope/
https://science.nasa.gov/mission/roman-space-telescope/galactic-bulge-time-domain-survey/
Hera and Plato
https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/hera-asteroid-mission-versus-boulders-what-next
https://www.esa.int/articles/about-us/directorates/operations/space-safety/hera/dimorphos-asteroid-casts-shade-on-its-didymos-parent
https://www.esa.int/missions/about-us/directorates/science/plato
BepiColombo
https://www.esa.int/articles/about-us/directorates/science/bepicolombo/latest-updates-bepicolombo-s-arrival-at-mercury
Artemis
https://www.nasa.gov/missions/artemis/nasas-artemis-iii-mission-to-test-future-moon-lander-operations/
https://www.nasa.gov/news-release/nasa-marches-toward-artemis-iii-mission-in-2027-names-crew-members/
https://www.nasa.gov/directorates/esdmd/nasa-strengthens-artemis-adds-mission-refines-overall-architecture/
https://www.nasa.gov/blogs/missions/2026/12/28/artemis-iii-sls-short-stack-arrives-at-pad-for-tanking-test/
https://www.nasa.gov/news-release/nasa-sets-artemis-iii-short-stack-rollout-tanking-test-coverage/
Asteroid 1999 AN10
https://neo.ssa.esa.int/search-for-asteroids?sum=1&des=137108
https://neo.ssa.esa.int/-/a-significant-number-of-large-near-earth-asteroids-will-have-close-approaches-over-the-next-few-years
https://neo.ssa.esa.int/documents/d/guest/newsletter-july-2025
Lucy
https://science.nasa.gov/mission/lucy/frequently-asked-questions/
https://science.nasa.gov/blogs/lucy/2026/10/28/nasas-lucy-reaches-trojan-asteroid-region-5-years-after-launch/
https://science.nasa.gov/blogs/lucy/2026/08/06/nasas-lucy-begins-camera-tests-ahead-of-2027-trojan-flybys/
https://www.nasa.gov/missions/hide-and-seek-how-nasas-lucy-mission-team-discovered-eurybates-satellite/
https://www.nasa.gov/wp-content/uploads/2020/11/lucy_press_kit_2.pdf
https://www.nasa.gov/centers-and-facilities/goddard/nasas-lucy-team-discovers-moon-around-asteroid-polymele/
MMX and ESCAPADE
https://www.esa.int/ESA_Multimedia/Images/2026/10/MMX_lifts_off_to_Mars_s_moon_Phobos
https://science.nasa.gov/directorates/smd/planetary-science-division/nasa-to-help-unlock-mysteries-of-mars-moons-in-upcoming-mission/
https://science.nasa.gov/science-research/heliophysics/nasas-escapade-completes-powered-earth-flybys-now-en-route-to-mars/

CREDITS
Our visuals include our own 3D visualizations based on NASA data and ESA data.
Music: Sir Cubworth - The Long Voyage to Outer Space (YouTube Audio Library)

**Etiketler:** 2027 in space, space calendar 2027, 2027 solar eclipse, August 2 2027 eclipse, Artemis III, Artemis 3 docking test, Mars opposition 2027, Jupiter opposition 2027, Lucy Trojan asteroids, Roman Space Telescope, BepiColombo, asteroid 1999 AN10, MMX Phobos, ESCAPADE Mars, space missions 2027, astronomy 2027

## Görsel plan denetimi (E)

Eksik yok; plan onaylanabilir.

Uyarılar:
- ⚠️ sahne 75: çapa 7.2 sn; 4-6 sn olmalı (E-a)
- ⚠️ HAREKET: hareketli 470 sn / sabit 37 sn (%93 hareketli; kendi 3B 294 sn)
- ⚠️ sahne 1: klip 8.2 sn > 8 sn (F-c)
- ⚠️ sahne 5: klip 8.1 sn > 8 sn (F-c)
- ⚠️ sahne 12: klip 9.17 sn > 8 sn (F-c)
- ⚠️ sahne 20: klip 8.03 sn > 8 sn (F-c)
- ⚠️ sahne 23: klip 8.07 sn > 8 sn (F-c)
- ⚠️ sahne 29: klip 9.97 sn > 8 sn (F-c)
- ⚠️ sahne 36: klip 9.17 sn > 8 sn (F-c)
- ⚠️ sahne 37: klip 9.43 sn > 8 sn (F-c)
- ⚠️ sahne 39: klip 8.23 sn > 8 sn (F-c)
- ⚠️ sahne 40: klip 9.43 sn > 8 sn (F-c)
- ⚠️ sahne 42: klip 8.47 sn > 8 sn (F-c)
- ⚠️ sahne 47: klip 11.87 sn > 8 sn (F-c)
- ⚠️ sahne 63: klip 8.17 sn > 8 sn (F-c)
- ⚠️ sahne 69: klip 10.27 sn > 8 sn (F-c)
- ⚠️ sahne 72: klip 9.8 sn > 8 sn (F-c)
