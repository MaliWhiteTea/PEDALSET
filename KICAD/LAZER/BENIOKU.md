# Lazer dosyaları

Bu SVG'ler KiCad'den **aynalanmış** alındı. kicad2falcon sitesi aynalama yapmaz, yalnızca renkleri ters çevirir. Falcon programında ayrıca aynalama yapma.

- Siteye SVG'yi yükle, "Negatife çevir" seçili kalsın, ölçüyü elle gir: SHIELD 51,0 x 53,3 mm, SOKET_KARTI 29,2 x 20,6 mm.
- Siyah alan yakılır (boya kalkar, asit bakırı eritir). Beyaz alan yol ve adacık olarak kalır.
- Yön kontrolü: "ALT" yazısı hem görüntüde hem bakırda düz okunmalı. Ters okunuyorsa kart yanlıştır.
- Adacık ortalarındaki 0,35 mm noktalar matkap ucunu yönlendirir.

## Matkap uçları

| Delik | Uç | Delikten sonra kalan en dar halka |
|---|---|---|
| Direnç, kondansatör, tel köprü | 0,8 mm | 0,80 mm |
| RJ45'in 8 ince bacağı | 0,8 mm | 0,36 mm (dışa doğru 1,26 mm) |
| Shield header pinleri, soket kartı 5'li header | 1,0 mm | 0,50 mm (uzun yönde 1,0 mm ve üstü) |
| Soket kartı tekli destek pinleri | 1,0 mm | 0,80 mm |
| RJ45 metal kılıf ayakları | 1,8 mm | 0,60 mm |
| RJ45 plastik ayakları | 3,3 mm | bakır yok |

KiCad'de değişiklik yapılırsa SVG yeniden alınmalı: B.Cu + Edge.Cuts, siyah-beyaz, Fit page to board, Mirrored plot AÇIK, Drill marks: Small.
