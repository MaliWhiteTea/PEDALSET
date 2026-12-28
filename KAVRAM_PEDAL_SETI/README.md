# Pedal seti kavram modeli (debriyaj, fren, gaz)

Son planı eldeki 4 adet 87 mm RC amortisörle gösterir, **baskıya hazır değildir**; dayanım hesabı yapılmadı.

- **Açmak için:** `pedal_seti.html` dosyasına çift tıkla. İnternet gerekmez.
- `pedal_seti.step`, `pedal_seti.stl`: bırakılmış konumda bütün set.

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
- Bütün delikler ve strok boyunca toplam 40 konumda çakışma yok.

Yeniden üretmek için:

    ~/.local/share/build123d/bin/python pedal_seti.py
    ~/.local/share/build123d/bin/python goruntuleyici_yap.py

`pedal_seti.html` içinde three-cad-viewer / three.js (MIT) gömülüdür.
