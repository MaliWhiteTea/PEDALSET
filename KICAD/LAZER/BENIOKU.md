# Lazer dosyaları

KiCad'de yollar üst yüzde (F.Cu), parçalar arka yüzdedir. Bu yüzden hiçbir adımda **aynalama yapma**: ne KiCad'de, ne sitede, ne Falcon'da. Kart bitince ters çevrilip kullanılır.

- Siteye SVG'yi yükle, "Negatife çevir" seçili kalsın, ölçüyü elle gir: SHIELD 51,0 x 53,3 mm, SOKET_KARTI 29,2 x 20,6 mm.
- Siyah alan yakılır (boya kalkar, asit bakırı eritir). Beyaz alan yol ve adacık olarak kalır.
- Yön kontrolü: "ALT" yazısı hem görüntüde hem bakırda düz okunmalı. Ters okunuyorsa kart yanlıştır.
- Adacık ortalarındaki 0,35 mm noktalar matkap ucunu yönlendirir.

- Boş alanlar GND dolgusudur, asit yalnızca kanalları eritir: SHIELD 5,9 cm² (%22), SOKET_KARTI 1,5 cm² (%25). Dolgu kanalı 0,8 mm, sıkışık yerlerde en az 0,5 mm.
- Shield'de soketin önündeki kenar bilerek bakırsız: altında Leonardo'nun ICSP pinleri var.
- Lehimden sonra 5V ile GND arasını, sonra her sinyal ile GND arasını multimetreyle kısa devre için ölç.

## Matkap uçları

| Delik | Uç | Delikten sonra kalan en dar halka |
|---|---|---|
| Direnç, kondansatör, tel köprü | 0,8 mm | 0,80 mm |
| RJ45'in 8 ince bacağı | 0,8 mm | 0,36 mm (dışa doğru 1,26 mm) |
| Shield header pinleri, soket kartı 5'li header | 1,0 mm | 0,50 mm (uzun yönde 1,0 mm ve üstü) |
| Soket kartı tekli destek pinleri | 1,0 mm | 0,80 mm |
| RJ45 metal kılıf ayakları | 1,8 mm | 0,60 mm |
| RJ45 plastik ayakları | 3,3 mm | bakır yok |

KiCad'de değişiklik yapılırsa SVG yeniden alınmalı: F.Cu + Edge.Cuts (B.Cu değil, orada yalnızca tel köprüler var), siyah-beyaz, Fit page to board, Mirrored plot KAPALI, Drill marks: Small.
