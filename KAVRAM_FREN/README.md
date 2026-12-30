# Fren pedalı kavram modeli

Fikri anlatmak içindir, **baskıya hazır değildir**. Fren tipi ve sensör seçimi kesinleşmedi; dayanım hesabı yapılmadı.

- **Açmak için:** `fren_pedali.html` dosyasına çift tıkla. İnternet gerekmez.
- `fren_pedali_*.step`, `fren_pedali_*.stl`: bırakılmış ve basılmış konum.
- `resimler/`: hazır görüntüler.

Kol 22 derece döner. Yay baştan itibaren sıkışır, kauçuk yaklaşık 18,7. derecede devreye girer.
Parçalar 0, 5,5, 11, 16,5 ve 22 derecede birbirine girmiyor.

Ölçüler `MODELLER` STL'lerinden alındı. Farklar: 8 mm mil ve rulman sığsın diye kolun mil ucu
9 yerine 11 mm yarıçaplı, mil yüksekliği 17 yerine 20 mm, taban kalınlığı 7 yerine 8 mm.

Sensörün önünde ters kutuplu iki mıknatıs var. Basit bir alan hesabında tek mıknatısın alanı
strokun son üçte birinde neredeyse hiç değişmedi; iki mıknatısta strok boyunca tek yönde değişti.

Yeniden üretmek için:

    ~/.local/share/build123d/bin/python fren_pedali.py
    ~/.local/share/build123d/bin/python goruntuleyici_yap.py

`fren_pedali.html` içinde three-cad-viewer / three.js (MIT) gömülüdür.
