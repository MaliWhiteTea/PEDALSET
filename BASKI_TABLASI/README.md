# Baskı tablası

STL parçalarını tarayıcıda tek tek ya da 22x22 cm tabla üzerinde birlikte incelemek için ortak modül. Kütüphane ve kurulum gerektirmez; pedal setine bağlı değildir.

- `gorucu.js`: `Gorucu` (STL okuma, çizim, kamera, tıklanan parçayı bulma) ve `Yerlesim` (taşma, çakışma, otomatik dizme).
- `tabla.html`: tabla sayfası. Solda gruplu liste, sağda tabla.

## Başka bir projede kullanmak

1. İki dosyayı bir klasöre kopyala (`tabla.html` adı `index.html` olabilir) ve `/*LISTE*/` yerine liste dosyasının yolunu yaz, örneğin `../baski/tabla.json`.
2. STL'leri ve resimleri `tabla.json` ile aynı klasöre koy. Parçalar baskı yönünde, z=0 üstünde ve ortalanmış olmalı.

```json
{"tabla": 220,
 "baglar": [{"ad": "Ana sayfa", "yol": "../"}],
 "gruplar": [{"k": "gaz", "ad": "Gaz"}],
 "parcalar": [{"dosya": "x.stl", "ad": "Ad", "resim": "resim/x.jpg", "adet": {"gaz": 2}, "malzeme": "PLA",
               "boy": [10, 10, 5], "gram": 3, "dk": 12, "olc": "", "renk": [0.2, 0.5, 0.8]}]}
```

`KAVRAM_ALTTAN_KUTU/baski_paketi.py` bunu kendisi yapar. Çakışma, parçaların dışbükey dış hattıyla bakılır; içbükey iki parçanın iç içe geçmesine izin vermez. Sayfa yerel dosya olarak değil, bir web sunucusundan açılınca çalışır.
