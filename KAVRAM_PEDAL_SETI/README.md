# Pedal seti kavram modeli (debriyaj, fren, gaz)

Son planı gösterir, **baskıya hazır değildir**; dayanım hesabı yapılmadı.

- **Açmak için:** `pedal_seti.html` dosyasına çift tıkla. İnternet gerekmez.
- `pedal_seti.step`, `pedal_seti.stl`: bırakılmış konumda bütün set.

| | Dönüş | Yatak | Yay hattı |
|---|---|---|---|
| Debriyaj | 22° | basılmış burç | arka destekte 3 delik |
| Fren | 13° | 688ZZ rulman | yay, 7,5 dereceden sonra TPU (23 mm çap, 22 mm boy) |
| Gaz | 25° | basılmış burç | tek yumuşak yay |

- Debriyaj, üst delikte: kuvvet yolun %46'sında tepe yapıyor, sonda tepeye göre %26 düşüyor. Orta delikte düşüş %10 kadar, alt delikte hiç düşmüyor.
  Oranlar yayın 13 mm ön sıkışmasına bağlı, yay sertliğine bağlı değil. Sürtünme hesaba katılmadı.
- Grafiklerdeki sertlikler tahmindir (`pedal_seti.py` içinde `PEDAL`).
- Frende yük hücresi için 25 mm çap, 10 mm kalınlık boşluk var; şimdilik dolgu parçası duruyor.
- Sensör: bırakılmışken S, basılınca N yüzü sensörün önüne gelir; SS49E'nin yazılı yüzü mıknatıslara bakarsa gerilim basınca düşer.
- Üç delik, üç ön gerilim ayarı ve strok boyunca toplam 50 konumda çakışma yok.

Yeniden üretmek için:

    ~/.local/share/build123d/bin/python pedal_seti.py
    ~/.local/share/build123d/bin/python goruntuleyici_yap.py

`pedal_seti.html` içinde three-cad-viewer / three.js (MIT) gömülüdür.
