# Pedal seti kavram modeli (debriyaj, fren, gaz)

Son planı eldeki 4 adet 87 mm RC amortisörle gösterir, **baskıya hazır değildir**; dayanım hesabı yapılmadı.

- **Açmak için:** `pedal_seti.html` dosyasına çift tıkla. İnternet gerekmez.
- `pedal_seti.step`, `pedal_seti.stl`: bırakılmış konumda bütün set.

## Pedal açısı ve kart kutusu

- Basılmazken yüz dikeyden 10°, **20° (önerilen)** ya da 30° geriye yatar. Her kademenin yüz bloğunda kendi delik çifti vardır: iki M4 vida sökülür, yüz kaydırılır. Kol ve amortisör yerleri değişmez.
- Topuk yerde (düz taban çizgisi, ayak yuvarlağı topuktan 185 mm kabul edildi): eski 5° sürücüye eğik hâlde uygun topuk yeri bulunamadı; üç kademede de temas strok boyunca yüzün içinde kalıyor.
- Kutu arka profilin arkasında durur, üstü tabanların üstüyle aynı hizadadır. Profile iki M5 ile bağlanır, vidalar kutunun içindedir. İki kapağı var: öndeki iki vidayla açılır, altında kablolar ve üç pedal soketi bulunur.
- Kartı köşe ayaklarındaki dört M3 vidanın başı kenarından tutar, kartta delik gerekmez. Kart boyu `pedal_seti.py` içindeki `KART_X`, `KART_Y`. Dizilim `KICAD/FILTRE_KARTI` ve `KICAD/SOKET_KARTI` dosyalarındandır (`pedal-semalari` dalı).
- **Soket paneli ayrı parçadır, açıklığı varsayımdır.** Ethernet soketinin gövde ölçüsü (16,26 x 13,1 x 15,75 mm) üreticinin çiziminden, yeri hesaptan gelir (`RJ_...` değerleri). Soket gelince ölçülmeli, yalnız bu panel yeniden basılmalı. Panel vidasızdır, kart kapağı açılınca yukarı çekilir.
- Kartın sağında ileride eklenebilecek ATmega328P devresi için boş yer var.

## Yay değişirse

Yaya göre değişen bütün baskı parçaları mor çizildi; kollar, taban ve TPU desteği aynı kalır. Kollar artık düz çubuktur.

| Pedal | Öndeki yay kulağı | Arka yay ayağı |
|---|---|---|
| Debriyaj | kolların dışında 2 düz levha, pedal yüzünün iki M4 vidasıyla | 3 delikli ayak, tabana 4 vida |
| Fren | 1 düz levha, solda | TPU desteğinin kenarında küçük ayak, 2 vida |
| Gaz | kolların arasında 2 yarım parça, 2 gömme M4; pim M5x16 setskur | alçak ayak, tabana 2 vida |

Yeni yayın boyu ve delikleri `pedal_seti.py` içindeki amortisör ölçülerine yazılır, `P` ve `h` ile yeri ayarlanır. Çok farklı boydaki yayda arka ayağın tabandaki vida yeri de değişebilir.

## Kablo yolu

- Sensör kartı ve kablo sağ kulaktaki kapağın altında kalır. Kablo kulaktaki kanaldan iner, tabanın altındaki tırnaklı kanaldan (6 mm genişlik, 5 mm derinlik, tırnakta 3,7 mm) arkaya gider ve profilin üstünden doğrudan kutuya girer. Kapağı arka dayama cıvatası tutar.
- Kutunun içinde soketlerin önünde kablo bağı köprüleri vardır.
- Turuncu çizgiler yalnız yolu gösterir. Kablonun kalınlığı ölçülmedi; kanal ona göre değişebilir (`KANAL_G`, `KANAL_D`).

## 3D baskı

Kural: basılacak her parça desteksiz basılabilmeli. `baski_denetimi.py` her parçayı baskı yönünde denetler: tablaya temas, 45 dereceden yatık çıkıntı, köprü açıklığı (en çok 10 mm), duvar (en az 1,2 mm), 220 x 220 mm tablaya sığma. Şu an hepsi geçiyor; en geniş köprü 7 mm.

| Parça | Tablaya gelen yüz |
|---|---|
| Taban | üst yüzü (ters basılır) |
| Yan kulaklar, kollar, açı bloğu | yan yüzü (sağ kulakta ve sağ kolda iç yüz) |
| Yay kulakları | debriyaj ve frende düz yüzü, gazda kola bakan yüzü |
| Sensör kapağı, kutunun iki kapağı | dış yüzü (ters basılır) |
| Pedal yüzü | düz arkası |
| Fren iticisi | yuvarlak yüzü |
| Arka yay ayakları, TPU desteği, kart kutusu | altı |
| Soket paneli, burç, ara parçası, dayama borusu, TPU | düz ucu |

- Vida delikleri 0,4-0,5 mm, geçmeler 0,2 mm (çapta) geniş çizildi. Yazıcıya göre deneme baskısıyla düzeltilmeli.
- Dilimleyicide açılıp denenmedi, basılmadı; dayanım hesabı yok.

| | Dönüş | Yatak | Amortisör | En sıkışık hâlde dibe kalan |
|---|---|---|---|---|
| Debriyaj | 22° | basılmış burç | 2 adet, kolların dışında yan yana; arka ayakta 3 delik | alt 2,8 / orta 4,8 / üst 7,1 mm |
| Fren | 13° | 688ZZ rulman | 1 adet solda; 7,5 dereceden sonra ortadaki TPU (23 mm çap, 22 mm boy) | 5,3 mm |
| Gaz | 23° | basılmış burç | 1 adet, iki kolun arasında | 2,6 mm |

## Amortisör ölçüleri

- Kumpasla ölçülen: açık 96,8 ve basılı 74,0 mm (dıştan dışa), strok 22,8; yay dış çapı 16,6; siyah uç deliği 5,0 ve kalınlığı 3,8; pirinç uç deliği 3,0 ve burç boyu 5,7.
- Tam açıkken deliklerin iç kenarları arası 82-84 mm ölçüldü (pirinç uç oynuyor). Delik yarıçapları eklenince merkezler arası 86-88 mm eder.
- Hesap iki kötü duruma göredir: bırakılmışken 85 mm, yani en kısa boyda bile yay 1 mm sıkışık ve pedal boşluksuz; dibe kalan pay en uzun boya göre. Oynama dinlenme ve basma açısını değiştirmez, ikisini de pedalın kendi dayamaları belirler.
- Siyah uç yay kulağına M5 ile, pirinç uç arka yay ayağına M3 ile bağlanır.
- Pedalı her zaman kendi dayaması durdurur, amortisör hiçbir delikte dibe vurmaz. Vidalı ön gerilim somunu kaldırıldı.

## Davranış

- Debriyaj, üst delikte: kuvvet yolun %56'sında tepe yapıyor, sonda tepeye göre %26 kadar düşüyor. Orta delikte düşüş %10 kadar, alt delikte neredeyse yok (%2).
  Oranlar yayın içindeki ön sıkışmaya bağlı (hesapta 5 mm, tahmin). Sürtünme ve yağ direnci hesaba katılmadı.
- Grafiklerdeki sertlikler tahmindir (`pedal_seti.py` içinde `K_YAY`, `ON_YUK` ve `tpu`).
- Frende yük hücresi için 25 mm çap, 10 mm kalınlık boşluk var; şimdilik dolgu parçası duruyor.
- Sensör: bırakılmışken S, basınca N yüzü sensörün önüne gelir; SS49E'nin yazılı yüzü mıknatıslara bakarsa gerilim basınca düşer.
- Bütün delikler, açı kademeleri ve strok boyunca toplam 120 konumda çakışma yok.

Yeniden üretmek için:

    ~/.local/share/build123d/bin/python pedal_seti.py
    ~/.local/share/build123d/bin/python baski_denetimi.py
    ~/.local/share/build123d/bin/python goruntuleyici_yap.py

`pedal_seti.html` içinde three-cad-viewer / three.js (MIT) gömülüdür.
