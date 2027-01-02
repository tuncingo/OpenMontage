# Yeni giriş klipleri ve lisans kararı (1 Ocak 2027)

| Sahne | Kayıt | Başlangıç | Kaynak sayfa |
|---|---|---|---|
| 101 (0-6 sn, sesli) | NHQ_2021_0708_NASA's Final Space Shuttle Launch 10th Anniversary Replay, STS-135 | 1148,2 sn | https://images.nasa.gov/details/NHQ_2021_0708_NASA's%20Final%20Space%20Shuttle%20Launch%2010th%20Anniversary%20Replay |
| 102 | aynı kayıt | 1155,75 sn | aynı |
| 103 | KSC-20260401-MH-JMB01-0001-Artemis_II_Launch_UAS_4K-M19183 | 18,5 sn | https://images.nasa.gov/details/KSC-20260401-MH-JMB01-0001-Artemis_II_Launch_UAS_4K-M19183 |
| 9 | EPICEarthMoonVideo (NASA/NOAA, 2015) | 7 sn | https://science.nasa.gov/resource/from-a-million-miles-away-moon-crossing-face-of-earth/ |
| 16 | KSC-20260830-MH-AJN01-0001-Roman_Space_Telescope_Isolated_Launch_and_Landing_Views-M26246 | 625 sn | https://images.nasa.gov/details/KSC-20260830-MH-AJN01-0001-Roman_Space_Telescope_Isolated_Launch_and_Landing_Views-M26246 |

Kullanılan bölümlerde haber kuruluşu görüntüsü, müzik ya da tanınabilir kişi yok; kayıtların açıklamasında üçüncü taraf telif notu yok.

## Sahne 9, ESA Proba-3: ÇIKARILDI
- Video sayfası "CC BY-SA 3.0 IGO or ESA Standard Licence" der: https://www.esa.int/ESA_Multimedia/Videos/2026/08/A_double_eclipse_for_Proba-3
- ESA kullanım koşulları madde (v): ticari kullanım için ESA'nın ayrı yazılı izni gerekir; ESA logosunun her kullanımı da önceden yazılı izin ister (klipte logo gömülü): https://www.esa.int/terms-and-conditions/terms-and-conditions-for-images-and-videos
- CC BY-SA 3.0 IGO ticari kullanıma izin verir, ama "benzer paylaşım" şartı kurgulanmış videoya da uzanabilir. Gelir getiren kanal için net izin sayılmadı.

## Seslendirmeden sonra eklenen gerçek klipler (NASA Image Library)

| Sahne | Kayıt | Başlangıç |
|---|---|---|
| 6 | KSC_12282026_Artemis III_Short Stack_Rollout | 512 sn |
| 40 | aynı kayıt; SLS_KSC_12282026_Artemis III Short Stack Rollout to Pad 39b broll | 193 sn; 452 sn |
| 41 | KSC-20261228-MH-JLS01-Artemis_III_Short_Stack_Rollout_VAB_To_LC39B-WON-M28755_1 | 62 sn |
| 36 (2. yarı) | SLS_KSC_12282026_Artemis III Short Stack Rollout to Pad 39b | 100 sn |
| 29 | jsc2022m000172_Earth_in_4K_Expedition_65_Edition | 820 sn |

Sahne 64 ve 66 ara kare üretilerek (ffmpeg minterpolate) yavaşlatıldı; 66'nın ikinci yarısı klipten tek karedir.

## Açılış değişikliği (2 Ocak 2027, Tunç'un isteği: başta 3-5 sn telsiz konuşması)

- Ses: aynı NASA kaydı (STS-135, 8 Temmuz 2011), 1095,55. saniyeden 4,1 sn. Kalkış spikeri yerine fırlatma ekibinin telsizi: "NTD, CLS, we are ready to go." / "All right, very good." Sözler NASA'nın kendi altyazı dosyasından; zamanı ses tanımayla eşleştirildi.
- Görüntü: 0-3 sn rampadaki Atlantis (kayıt 1123,8. sn), 3 sn'den sonra kalkış. Telsiz, geri sayım T-31 sn'de beklerken konuşulmuştur; ses ve görüntü aynı yayındandır ama aynı ana ait değildir (kurgu).
- Üretim: `tools/3d/takvim2027/ses.sh`, sonra `acilis.sh`, sonra `ses_tam.py`.
