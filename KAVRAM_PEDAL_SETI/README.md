# Pedal seti kavram modeli (debriyaj, fren, gaz)

Son planı eldeki 4 adet 87 mm RC amortisörle gösterir, **baskıya hazır değildir**; dayanım hesabı yapılmadı.

- **Açmak için:** `pedal_seti.html` dosyasına çift tıkla. İnternet gerekmez.
- `pedal_seti.step`, `pedal_seti.stl`: bırakılmış konumda bütün set.

## Pedal açısı ve kart kutusu

- Basılmazken yüz dikeyden 10°, **20° (önerilen)** ya da 30° geriye yatar. Her kademenin yüz bloğunda kendi delik çifti vardır: iki M4 vida sökülür, yüz kaydırılır. Kol ve amortisör yerleri değişmez.
- Topuk yerde (düz taban çizgisi, ayak yuvarlağı topuktan 185 mm kabul edildi): eski 5° sürücüye eğik hâlde uygun topuk yeri bulunamadı; üç kademede de temas strok boyunca yüzün içinde kalıyor.
- Kutu arka profile iki M5 ile bağlanır. Pedal soketleri kapak açılmadan takılır, önündeki rafta kablo bağı yuvaları var. Kart köşe ayaklarında durur, vida deliği gerekmez.
- Kart boyu `pedal_seti.py` içindeki `KART_X`, `KART_Y` ile, ek devre yeri `EK_YER` ile değişir. Dizilim `KICAD/FILTRE_KARTI/FILTRE_KARTI.perf` dosyasındandır (`pedal-semalari` dalı).
- Çıkış paneli düz ve sökülebilir; soket seçilince delinecek. Yanda ileride eklenebilecek ATmega328P devresi için 49 mm genişlikte boş bölme var.

| | Dönüş | Yatak | Amortisör | En sıkışık hâlde dibe kalan |
|---|---|---|---|---|
| Debriyaj | 22° | basılmış burç | 2 adet, kolların dışında yan yana; arka destekte 3 delik | alt 3,0 / orta 5,6 / üst 8,8 mm |
| Fren | 13° | 688ZZ rulman | 1 adet solda; 7,5 dereceden sonra ortadaki TPU (23 mm çap, 22 mm boy) | 6,9 mm |
| Gaz | 25° | basılmış burç | 1 adet, iki kolun arasında | 2,8 mm |

## Amortisör ölçüleri

- Kumpasla ölçülen: açık 96,8 ve basılı 74,0 mm (dıştan dışa), strok 22,8; yay dış çapı 16,6; siyah uç deliği 5,0 ve kalınlığı 3,8; pirinç uç deliği 3,0 ve burç boyu 5,7.
- **Ölçülmeyen:** iki delik merkezinin arası. Fotoğraftan açıkken 88,2 mm alındı (yaklaşık ±0,6). Parça basılmadan önce ölçülmeli.
- Siyah uç kola M5 ile, pirinç uç arka desteğe M3 ile bağlanır. Boşlukları basılmış ara parçaları doldurur.
- Pedalı her zaman kendi dayaması durdurur, amortisör hiçbir delikte dibe vurmaz. Vidalı ön gerilim somunu kaldırıldı.

## Davranış

- Debriyaj, üst delikte: kuvvet yolun %56'sında tepe yapıyor, sonda tepeye göre %25 kadar düşüyor. Orta delikte düşüş %6 kadar, alt delikte yok.
  Oranlar yayın içindeki ön sıkışmaya bağlı (hesapta 5 mm, tahmin). Sürtünme ve yağ direnci hesaba katılmadı.
- Grafiklerdeki sertlikler tahmindir (`pedal_seti.py` içinde `K_YAY`, `ON_YUK` ve `tpu`).
- Frende yük hücresi için 25 mm çap, 10 mm kalınlık boşluk var; şimdilik dolgu parçası duruyor.
- Sensör: bırakılmışken S, basınca N yüzü sensörün önüne gelir; SS49E'nin yazılı yüzü mıknatıslara bakarsa gerilim basınca düşer.
- Bütün delikler, açı kademeleri ve strok boyunca toplam 120 konumda çakışma yok.

Yeniden üretmek için:

    ~/.local/share/build123d/bin/python pedal_seti.py
    ~/.local/share/build123d/bin/python goruntuleyici_yap.py

`pedal_seti.html` içinde three-cad-viewer / three.js (MIT) gömülüdür.
