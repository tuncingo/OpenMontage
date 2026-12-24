# Yönetmen Son Kontrol — 2026-12-22-nasa-s-roman-space-telescope-first-images-7-dec-20

**Karar:** 🔴 Düzeltme gerekiyor
**Genel puan:** 5.9/10 · **Sorun:** 51
**Türlere göre:** teknik 11 · etiket 8 · kredi 7 · tekrar 10 · okunabilirlik 10 · artefakt 4 · tempo 1

## Zaman sırasıyla sorunlar
- **00:00** [teknik] İlk karenin sol üçte biri çok koyu, neredeyse düz lacivert-siyah; açılış karesi planlanan parlaklıkta görünmüyor. Ölçüm dosyası (kontrol/luma.txt) boş olduğu için sayısal doğrulama yapılamadı.
  - Çözüm: İlk kareyi mozaiğin yoğun yıldızlı parlak mavi bölgesine kaydır ve kurul_luma.py ile ölç (ilk kare en az 52, yöntem uyarı eşiği 100).
- **00:05** [etiket] İzlenen karelerde kendi grafik ve diyagramlarımızın hiçbirinde ILLUSTRATION etiketi görünmüyor: 00:05 sayaç, 00:20 halka, 00:35-00:40 film şeridi, 00:55-01:00 mesafe çizgisi, 01:10-01:15 tayf, 01:30 aynalar, 01:40-01:45 alan kutuları, 01:50-01:55 sayaç kartları, 02:25 baskı ölçeği. Yalnızca 00:50'de 'SCHEMATIC' var. Sahne planında bu sahneler için etiket yazılı.
  - Çözüm: Plandaki 'etiket' alanını bu sahnelerde ekrana bastır (en az 36 px, sahnenin ilk karesinden itibaren) ve kaynak satırıyla birlikte göster.
- **00:05** [kredi] Durağan fotoğraf ya da diyagram gibi görünen birçok sahnede kaynak satırı 'Video: NASA, STScI, Caltech/IPAC' diyor (00:05, 00:15-00:20, 00:35-00:55, 01:10-01:15, 01:30-01:55, 02:25). Karelerden arka planın video mu fotoğraf mı olduğu doğrulanamıyor. Tur videosuysa credits.txt'deki 'Producer: Scott Wiessinger' kısmı ekranda eksik.
  - Çözüm: Render girdisinde her arka planın dosyasını kontrol et: fotoğrafsa 'Image:' yaz, tur videosuysa credits.txt'deki tam krediyi (Producer dahil) göster.
- **00:05** [tekrar] Renk dengesi: 00:05-01:05 arası neredeyse tamamen aynı galaksi merkezi mozaiğinin turuncu-kahverengi kırpımları. İkiden fazla tek tonlu görüntü art arda geliyor ve tek ton dizisi 30 saniyeyi belirgin biçimde aşıyor.
  - Çözüm: 00:25-01:05 arasına mozaiğin mavi üst bölgesinden kırpımlar ile parlak Carina/Orion ara görüntüleri serpiştir; karartma yapma.
- **00:15** [tekrar] 00:15 ve 00:20 aynı turuncu çekirdek kadrajı; yalnızca halka ve etiket ekleniyor, yakınlaşma çok az. Görüntü 4 saniyeden uzun süre neredeyse aynı kalıyor.
  - Çözüm: Yaklaşmayı belirginleştir ya da halka girerken ikinci, daha sıkı bir kırpıma kes.
- **00:25** [kredi] 00:25 ve 00:30 karelerinde (galaksi merkezi mozaiği kırpımları) kaynak satırı yok. Animasyondan fotoğrafa dönülen ara kesitlerde kredi düşmüş olabilir.
  - Çözüm: Bu kırpımlara 'Image: NASA, STScI, Caltech/IPAC' kaynak satırını ekle.
- **01:15** [teknik] Tayf grafiğinde 01:10'da görünür ışık içinde duran kırmızı şerit, 01:15'te kızılötesi bölümüne katılıyor. Kırmızı görünür ışık değilmiş ve kızılötesi kırmızı görünürmüş izlenimi veriyor.
  - Çözüm: Kırmızıyı VISIBLE bölümünde tut; kızılötesini ayrı bir ayraçla ve görünür renklerden farklı, taralı ya da nötr bir dolguyla çiz.
- **01:30** [okunabilirlik] Kanıt sayacı kutusu (2, ROMAN AND HUBBLE), soldaki aynanın 'about 2.4 m' yazısının üstüne biniyor; yazı okunmuyor.
  - Çözüm: Ayna grafiğini aşağı kaydır ya da ölçü yazılarını kanıt kutusunun altına al; kutu kaybolmadan ölçü yazısı girmesin.
- **01:35** [artefakt] Carina görüntüsünün dört kenarında ince koyu bir çerçeve görünüyor ve görüntü hafif yumuşak; tam ekran doldurmuyor.
  - Çözüm: Ölçeği en az 1.03 yaparak kenar boşluğunu kapat ve daha yüksek çözünürlüklü kaynaktan kırp.
- **01:45** [artefakt] ROMAN VIEW çerçevesinin alt çizgisi 'at least 100× the area' yazı kutusunun üzerinden geçiyor.
  - Çözüm: Çerçeveyi küçültmeden yukarı al ya da yazıyı çerçevenin tamamen altına veya içine yerleştir; iki kutuyu birlikte yeniden oranla.
- **01:45** [teknik] Çizilen ROMAN çerçevesinin alanı HUBBLE kutusunun gözle ölçülen yaklaşık 70-90 katı; ekrandaki 'en az 100 kat' ifadesiyle uyuşmuyor. Sahnede 'şematik' etiketi de yok.
  - Çözüm: HUBBLE kutusunu, Roman çerçevesinin alanının en fazla yüzde 1'i olacak şekilde küçült (her kenar en fazla onda bir) ve 'ILLUSTRATION (FIELD SIZES ARE SCHEMATIC)' etiketi ekle.
- **02:10** [tekrar] Yedi ilk görüntü ızgarası 02:10 ve 02:15'te aynı; yalnızca başlık kayboluyor. Planlanan LMC karosuna yaklaşma bu karelerde görünmüyor.
  - Çözüm: Yaklaşmayı daha erken başlat ve LMC karosunu belirgin biçimde büyüt.
- **02:20** [okunabilirlik] Orion başlık şeridi çerçevenin sağ kenarına kadar uzanıyor, yüzde 10 güvenli alanı aşıyor. Karede yazı henüz açılma aşamasında, yalnızca 'OR' okunuyor.
  - Çözüm: Başlığın punto ve kutu genişliğini güvenli alana sığdır; açılma animasyonunu kısalt.
- **02:25** [teknik] Baskı ölçeği sahnesinde planlanan insan silueti yok; 15 fit yüksekliğin neye göre büyük olduğu anlaşılmıyor. Bu karede siluet henüz girmemiş de olabilir.
  - Çözüm: Baskının yanına sahnenin başından itibaren 6 fitlik insan silueti koy.
- **02:30** [tekrar] Aynı yıldız alanı 02:30 ve 02:35 karelerinde neredeyse hiç değişmiyor (4 saniyeden uzun aynı resim).
  - Çözüm: İkinci bir kırpıma kesin veya hareketi belirgin biçimde artırın.
- **02:50** [etiket] Kendi diyagram, kart, sayaç ve zaman çizgisi karelerinde 'ILLUSTRATION (...)' etiketi görünmüyor (02:45, 02:50, 02:55, 03:15, 03:20, 03:30, 03:45, 03:55-04:15, 04:25-04:35, 04:45-04:55). Oysa sahne_plani.json bu sahnelere etiket tanımlıyor. 03:15'te yalnızca 'NOT TO SCALE' var.
  - Çözüm: Plandaki 'etiket' alanını bu sahnelerde ilk kareden itibaren ekrana basın.
- **02:50** [okunabilirlik] Diyagramdaki 'BRIGHTNESS' etiketi küçük ve parlaklık eğrisinin tepesi yazının içinden geçiyor.
  - Çözüm: Eğriyi aşağı alın veya etiketi panelin dışına, en az 48 px boyutunda yerleştirin.
- **03:00** [kredi] Uzun 'Image Processing' kredi satırı ekrandan taşıyor; soldaki 'Video: NASA, STScI, Caltech/IPAC' kısmı ve 'Image' kelimesinin ilk harfi kesik.
  - Çözüm: Krediyi iki satıra bölün veya sığacak şekilde küçültün; kurum adları mutlaka görünsün.
- **03:05** [etiket] Veri animasyonundan alınan kare beyaz baskı çerçevesinde, hiçbir etiket olmadan gösteriliyor (planda 'ILLUSTRATION (OUR GRAPHIC)' ve 'FROZEN' yazısı var, ikisi de görünmüyor). Bir önceki canlı animasyondan yalnızca arka planla ayrılıyor.
  - Çözüm: Etiketi ve 'FROZEN' yazısını ekleyin.
- **03:30** [okunabilirlik] Kanıt sayacı ('5 EVIDENCE / CORONAGRAPH TEST') diyagramdaki 'STAR GLARE' başlığının üstüne biniyor.
  - Çözüm: Başlığı ve paneli aşağı alın veya sayaç kapandıktan sonra başlığı gösterin.
- **03:35** [kredi] Koronagraf veri animasyonu gösterilirken kaynak satırı 'NASA, STScI, Caltech/IPAC' olarak kalıyor; credits.txt'teki Coronagraph-CLIP kredisi (NASA, JPL, Caltech/IPAC, STScI; Garreth Ruane, Joon Seo) eksik. 03:05 (LMC klip karesi) ve 03:50 (Beta Carinae karesi) için de görüntü işleme adları yok.
  - Çözüm: Klip veya kare ekrandayken kaynak satırını o varlığın credits.txt kredisine çevirin; durağan karelerde 'Video:' yerine 'Image:' yazın.
- **03:35** [okunabilirlik] Alttaki 'PROCESSED DATA ANIMATION' etiketi kaynak satırı kutusuna değiyor ve animasyon çerçevesinin kenarını kesiyor; 03:40'taki aynı etiketten farklı boyut ve konumda.
  - Çözüm: 03:40'taki stil ve konumu kullanın; kaynak satırıyla çakışmasın.
- **03:50** [artefakt] Ok çizimi bozuk görünüyor: soluk ok ucu, parlak çizginin ucundan kopuk ve kaymış (çift ok izlenimi).
  - Çözüm: Ok ucunu çizginin bitişine hizalayın ve aynı opaklıkta çizin.
- **03:55** [tempo] 'NO KNOWN PLANETS' kartı yaklaşık 10 saniye neredeyse aynı kalıyor; 04:00'te yalnızca bir satır ekleniyor, kartın alt yarısı boş. Plandaki 'doğrudan görüntülemeye' ok adımı bu karelerde görünmüyor.
  - Çözüm: Üçüncü adımı (ok) daha erken gösterin veya kartı küçültüp ikinci bir görüntüye kesin.
- **04:05** [tekrar] Aynı koronagraf maskesi diyagramı ve aynı soluk mavi-gri arka plan 04:05-04:15 boyunca sürüyor; 04:10 ile 04:15 neredeyse aynı (yalnızca soru işareti eklenmiş). Panelin büyük kısmı boş.
  - Çözüm: Ortada bir yakınlaştırma veya kesme ekleyin, ya da 3-5 saniyelik renkli bir ara görüntü koyun; arka planı daha dokulu ve parlak seçin.
- **04:20** [okunabilirlik] 'FORNAX A: ~65 MILLION...' başlığı sağ kenardan taşıyor; 'LY' ve cümlenin sonu görünmüyor.
  - Çözüm: Metni genişliğe sığdırın (daha küçük punto veya iki satır: 'FORNAX A' / '~65 MILLION LY') ve %10 güvenli alanda tutun.
- **04:20** [teknik] Fornax A karesi koyu ve soluk gri; sol yarıda doku ve kontrast çok az, galaksi çekirdeği seçilmiyor.
  - Çözüm: Plandaki gibi parlak çekirdeğe ve yakın yıldızlara sıkı kırpım yapın; gri pus alanlarını kadraj dışında bırakın, en fazla %15 parlaklık ve kontrast artışı uygulayın.
- **05:00** [kredi] Kendi kart, sayaç ve diyagramlarımızın altında yalnız 'Video: NASA, STScI, Caltech/IPAC' yazıyor. Grafiğin bize ait olduğu ve iddianın kaynağı (yayın planındaki S kaynakları) belirtilmiyor; durağan fotoğraf zemini de 'Video' diye geçiyor gibi görünüyor.
  - Çözüm: Kaynak satırını 'Graphic: Rebel Minds · Source: NASA ... · Background: NASA, STScI, Caltech/IPAC' biçiminde yaz; fotoğraftan üretilen zeminlerde 'Image:' kullan.
- **05:15** [etiket] Tam ekran yoğun yıldız alanı karesinde (planda SVS 14452 simülasyonu) ne ILLUSTRATION (SIMULATION) etiketi ne de kaynak satırı var. İzleyici bunu gerçek Roman görüntüsü sanabilir.
  - Çözüm: Klibin ilk karesinden sonuna kadar ILLUSTRATION (SIMULATION) etiketi ve NASA's Goddard Space Flight Center / Matthew Penny (LSU) kaynak satırı tam opak görünsün.
- **05:20** [okunabilirlik] Alt ortada neredeyse görünmeyen soluk bir yazı var; fotoğraf üzerinde okunmuyor. İki ince dilim çerçevesi de zayıf kalıyor.
  - Çözüm: Yazıyı yerel gölgeli kutuda tam opak göster, çerçeveleri en az 6 px parlak çiz.
- **05:35** [teknik] 05:35-05:50 arasında kahverengi-turuncu tek tonlu görüntüler art arda geliyor (mozaik, turuncu zeminli alıntı kartı, tur klibi). Süre 30 saniyenin altında, yalnız uyarı.
  - Çözüm: Bu dizinin ortasına mavi ağırlıklı bir Carina veya mozaik üst bölge kırpımı koy.
- **05:45** [tekrar] 05:45 ve 05:50 kareleri aynı galaksi merkezi görüntüsünün neredeyse aynı hali; çok yavaş hareketle 4 saniyeden uzun kalıyor. Planlanan sahne içi kesme görülmüyor.
  - Çözüm: Sahnenin ortasında farklı bir bölgeye veya renkli bir ara görüntüye kes.
- **05:55** [etiket] Kendi diyagram ve kartlarımızda (05:55-06:05, 06:10-06:20, 06:25-06:45, 07:00, 07:10-07:25) ILLUSTRATION (...) etiketi görünmüyor. Yalnız 06:50-06:55 'our illustration' ve 07:05 'ILLUSTRATION' var. 05:10 ve 05:20'de yalnız 'SCHEMATIC' yazıyor.
  - Çözüm: Plandaki etiketleri (ör. ILLUSTRATION (OUR DIAGRAM), ILLUSTRATION (OUR EVIDENCE CARD), ILLUSTRATION (SLICE POSITIONS SCHEMATIC)) tek biçimde ekrana koy.
- **05:55** [okunabilirlik] Sol üstteki EVIDENCE izleyicisi diyagram panelinin içine giriyor ve güneşin ışınlarıyla çakışıyor (05:55, 06:00, 07:00).
  - Çözüm: Kanıt izleyicisi açıkken güneşi ve paneli aşağı ya da sağa kaydır.
- **05:55** [tekrar] 05:55-07:15 arasında aynı koyu panel ve turuncu güneş düzeni baskın; 06:25 ile 06:30 kareleri pratikte aynı (6 saniyeyi aşan durağanlık). Adım adım diyagram bilinçli, ancak aradaki değişim küçük.
  - Çözüm: Uzun sahnede 16 sn civarındaki nesne yakınlaştırmasını belirginleştir, 06:25-06:35 arasına yakın plan veya 3 saniyelik renkli ara görüntü koy.
- **06:10** [teknik] Kare neredeyse boş büyük bir koyu panel ve tek kısa çizgiden oluşuyor; zeminin büyük bölümünü kapatıyor.
  - Çözüm: Üç düşüşü ve başlığı sahnenin ilk saniyesinde göster; panel içerikle birlikte açılsın.
- **06:40** [artefakt] Yörünge elipsi kaldırılınca güneş diskinin üstünde iki koyu yatay çizgi ve ışınlarda kesikler kalıyor (06:40 ve 06:45). Çizim hatası gibi görünüyor.
  - Çözüm: Elipsin koyu gölge/kontur katmanını da aynı anda kaldır.
- **07:05** [teknik] Kara delik mercek animasyonu çok koyu; parlak sahnelerin arasında karanlık bir delik gibi duruyor.
  - Çözüm: En çok +%15 parlaklık ver ve en çok 3 saniye tutup parlak mozaik kırpımına kes.
- **07:15** [okunabilirlik] 'an ordinary star' yazısının sonu güneş ışınlarıyla çakışıyor.
  - Çözüm: Etiketi biraz sola veya aşağıya al.
- **07:25** [okunabilirlik] 'the strangest: no star at all' yazısı parlak bulutsu üzerinde çok soluk, telefonda okunmuyor. Kare bir geçiş anı olabilir.
  - Çözüm: Yazıyı tam opak, beyaz, en az 48 px ve yumuşak koyu gölge kutusuyla göster; solma süresini kısalt.
- **07:25** [etiket] Gerçek Carina fotoğrafının üzerine çizilmiş gezegen halkası etiketsiz ve kaynakta çizim olduğu belirtilmiyor; gerçek bir nesne sanılabilir.
  - Çözüm: ILLUSTRATION (OUR MARKER ON REAL PHOTO) etiketi ekle veya işaretçiyi fotoğraf yerine diyagram panelinde göster.
- **07:30** [etiket] Kendi çizimimiz olan mikromercek diyagramlarında (07:30, 07:40) ILLUSTRATION etiketi yok. Sayaç, kart ve zaman çizelgesi sahnelerinde (07:45, 07:50, 07:55, 08:25, 08:45, 09:10, 09:20) ve soru işaretli ikonlarda (09:00) da görünmüyor. Yalnızca 09:25-09:30 diyagramında 'SCHEMATIC' yazıyor. Kaynak satırı çoğunda yalnızca arka planı gösteriyor.
  - Çözüm: Tüm çizim sahnelerine plandaki 'ILLUSTRATION (OUR DIAGRAM / CARD)' etiketini ekleyin; en azından diyagram ve gerçek fotoğraf üstü işaret sahnelerinde zorunlu olsun.
- **07:30** [tekrar] 07:30-07:55 arasında örneklenen altı karenin beşi aynı düzende: nebula/yıldız arka planı üzerinde ekranın büyük kısmını kaplayan koyu lacivert panel (diyagram, sayaç, model kartı). Görsel tekdüzelik oluşuyor, fotoğraf da büyük ölçüde karartılıyor.
  - Çözüm: Paneli kaldırıp yalnızca metin arkasında yumuşak yerel gölge kullanın; diyagramı tam ekrana parlak kalın çizgilerle çizin, araya tam ekran bir görüntü koyun.
- **08:00** [teknik] 08:00, 08:05 ve 08:10 kareleri art arda üç tek tonlu kahverengi/turuncu görüntü (en fazla iki kuralı aşılıyor).
  - Çözüm: Araya mavi ağırlıklı bir Carina/Orion kırpımı koyun ya da 08:00 çapa karesini mozaiğin mavi üst bölümünden seçin.
- **08:10** [etiket] Gerçek galaksi merkezi fotoğrafının üzerine onlarca karadelik noktası çizilmiş. Karede 'EXPECTED / NOT DETECTED' ya da 'ILLUSTRATION' yazısı yok; izleyici bunları tespit edilmiş nesneler sanabilir. 08:05'teki halka işaretinde de etiket görünmüyor (kaynak satırı henüz gelmemiş olabilir).
  - Çözüm: İlk kareden itibaren büyük bir 'ILLUSTRATION (EXPECTED, NOT DETECTED)' etiketi ve halka için 'ILLUSTRATION (OUR MARKER ON REAL PHOTO)' etiketi ekleyin.
- **08:15** [teknik] Karadelik mercek animasyonu neredeyse tamamen siyah, koyu bir kare. İnce çizgiler telefonda zayıf kalır. ILLUSTRATION etiketi bu anda henüz yazılıyor ('LLUSTRA').
  - Çözüm: Klibi kısa tutun, en fazla +%15 parlaklık verin; etiketi yazı efekti olmadan ilk kareden tam gösterin.
- **08:30** [tekrar] Yedi ilk görüntü ızgarası 08:30-08:35 boyunca neredeyse aynı; yalnız iki yuvaya yazı geliyor (4 sn'den uzun aynı resim).
  - Çözüm: Yazılar geldikten sonra ızgarada belirgin bir yakınlaştırma veya döşeme kesmesi yapın.
- **08:30** [kredi] Sabit fotoğraflardan oluşan ızgarada kaynak satırı 'Video:' diye başlıyor. Kurum adları credits.txt ile uyumlu, yalnız tür ifadesi yanıltıcı.
  - Çözüm: Sabit görüntü sahnelerinde 'Image:' kullanın.
- **08:45** [tekrar] NASA blog kartı 08:45-08:50 boyunca aynı kompozisyonda; yalnız tarih satırı ekleniyor (4 sn'den uzun). Benzer durum 09:15-09:20 (12 MIN) ve 09:25-09:30 (yıldız diyagramı) için de geçerli, ancak onlarda hareket daha belirgin.
  - Çözüm: Kartın ortasında arka plan kırpımını değiştirin veya tarihe yakınlaştırın.
- **09:05** [teknik] Zaman çizelgesi sahnesi boş bir koyu panelle açılıyor; ekranın çoğunda hiçbir içerik yok.
  - Çözüm: Panel ile birlikte ilk tarih ve çizgiyi aynı anda gösterin.
- **09:35** [kredi] LMC değişen yıldız klibinde kaynak satırı ekrana sığmıyor. Soldan kesilmiş; 'mage Processing: ...' diye başlıyor ve 'NASA, STScI, Caltech/IPAC' kısmı hiç görünmüyor. credits.txt ile ekrandaki kredi bu karede uyuşmuyor.
  - Çözüm: Kaynak satırını iki satıra bölün veya kısaltın (ör. 'NASA, STScI, Caltech/IPAC; işleme: A. Pagan vd.') ve güvenli alan içinde tutun. Aynı klibin 07:30 öncesindeki ilk kullanımını (sahne 30) da kontrol edin.

## Bölüm bölüm notlar
- 00:00-02:25 (6/10): 30 karenin tamamı izlendi (00:00-02:25, 5 saniyede bir); kareler arasındaki hareket, kesmeler ve süreler doğrulanamaz. Etiket: kendi grafiklerimizde ILLUSTRATION etiketi görünmüyor; bu aralıkta örneklenen karelerde NASA CI Lab animasyonu ya da başka CGI karesi yok. Kredi: ekranda okunan kurum adları (NASA, STScI, Caltech/IPAC; Producer satırı; Beta Carinae için JPL) credits.txt ile uyumlu; ekranda lisans ifadesi gösterilmiyor; eksik kaynak satırı ve 'Video:' ön eki yukarıda belirtildi. Renk: ilk bir dakika turuncu-kahverengi ağırlıklı, 01:10'dan sonra mavi ve renkli görüntülerle dengeleniyor. Görsel tür: sahne planında art arda aynı tür görülmedi; ekranda ise 01:50 ve 01:55 benzer koyu mavi kart düzeninde. Yapay görüntü: izlenen karelerde AI izi yok, AI payı yüzde 0 (planda da ai_gorsel yok). 00:00, 00:45, 01:05, 01:40, 02:10 ve 02:20'deki yarım yazılar giriş animasyonu sayıldı.
- 02:30-04:55 (5/10): Bu grupta yapay zekâ görüntüsü görülmedi (süre payı %0). Ekrandaki kurum kredileri genel olarak credits.txt ile uyumlu; istisnalar yukarıdaki kredi maddelerinde. Renk dengesinde arka arkaya turuncu/kahverengi tek ton sorunu yok; diyagram arka planlarında mavi-gri ton sık tekrarlanıyor. Plana göre bu aralıkta art arda aynı görsel türde sahne yok. İlk kare bu grubun dışında. 04:25'te '2.3 billion years' ve 04:35'te '3' sayaç ara değerleri; sayacın anlatımdaki 'yaklaşık 3 milyar' ve 'dört' değerine ulaşıp yeterince ekranda kaldığı videoda kontrol edilmeli. 02:30, 03:10 ve 04:30 karelerinde kaynak satırının görünmemesi veya kartın boş olması geçiş anı gibi duruyor (03:10'da yalnızca kaynak satırı var), sorun sayılmadı. kontrol/luma.txt okunduğunda boştu, parlaklık değerlendirmesi gözle yapıldı.
- 05:00-07:25 (6/10): 30 karenin tamamı izlendi. Yapay zeka görseli görülmedi (AI payı %0). Ekranda görünen NASA/STScI/Caltech/IPAC, Goddard CI Lab, Matthew Penny (LSU) ve Scott Wiessinger kredileri credits.txt ile uyuşuyor; eksik olan 05:15'teki kaynak satırı ve grafiklerin kendi kaynak bilgisi. İlgisiz görsel yok. Büyük yazılar genel olarak telefonda okunaklı. Parlaklık değerlendirmesi gözle yapıldı; kontrol/luma.txt boş, ölçüm sonucu kullanılamadı. İlk kare bu grupta değil. Kareler 5 saniye aralıklı olduğundan süre tespitleri yaklaşık.
- 07:30-09:45 (6.5/10): 07:30-09:45 arası 28 karenin tümü incelendi. Görüntüler uzayla ve konuyla ilgili; yapay (AI) görüntü görülmedi (AI payı %0); belirgin bozulma, filigran veya tamamen boş ekran yok. Büyük yazılar telefonda okunuyor; 'none yet' (08:25) gri ve düşük kontrastlı. credits.txt, ekranda görülen kurumlarla genel olarak uyumlu (NASA/STScI/Caltech-IPAC, Goddard CI Lab, Beta Carinae JPL, LMC görüntü işleme); asıl sorun 09:35'teki kesik satır. 07:35, 08:05, 08:15, 08:40, 09:05 ve 09:15 karelerinde kaynak satırı yok ya da soluk; bunların çoğu giriş/çıkış solması olabilir. Renk dengesi genel olarak iyi (mavi ve turuncu dönüşümlü); tek tonlu dizi 08:00-08:10'da. kontrol/luma.txt boş olduğu için parlaklık yalnızca gözle değerlendirildi. İlk kare bu grupta değil. Aynı tür ardışıklığı ve görüntü süresi 5 sn aralıklı örneklerden tahmin edildi.

## Yöntem denetimi (E): parlaklık, doku ve renk dengesi

```
GEÇTİ: final.mp4 — ilk kare luma 103.9 (eşik 52) · UZUN video, 2 sn arayla örneklendi, 296 kare · ort 72.1, min 8.2, p10 53.9 · kontrast(std) ort 33.5, min 16.0, p10 21.3 · gri/beyaz 2 sn, doku p10 21.18, cam gibi 0 sn · tek ton: ort 0.18, 27/296 örnek tek tonlu, en uzun dizi 14 sn (bilgi)
YÖNTEM-UYARISI (bölüm E-h, bloklamaz): final.mp4 — ortalama luma 72.1 < 80
```

YÖNTEM-UYARISI satırları (E-h) bloklamaz; eşikleri henüz izleyici verisiyle doğrulanmadı.
