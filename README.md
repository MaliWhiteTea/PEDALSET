# PEDALSET

3D baskıyla evde yapılan sim yarış pedal seti: gaz, fren ve debriyaj. Pedalların konumunu hall sensörler okur, Arduino Leonardo bilgisayara oyun kolu olarak bildirir.

**[Siteyi aç](https://maliwhitetea.github.io/PEDALSET/)**: 3D model, parça listesi, baskı tablası ve simülasyon.

[![Pedal seti 3D modeli](https://maliwhitetea.github.io/PEDALSET/resim/model.jpg)](https://maliwhitetea.github.io/PEDALSET/alttan-kutu/)

## Durum

| Bölüm | Durum |
|---|---|
| Mekanik | Tasarım hazır, ilk baskı yapılmadı. Bazı parçalar ölçü bekliyor |
| Elektronik | Şemalar ve kartlar çizildi, henüz yapılmadı |
| Yazılım | Yeni sürüm derleniyor ve simülasyonda çalışıyor, gerçek kartta denenmedi |

## Dallar

| Dal | İçinde ne var |
|---|---|
| `main` | Potansiyometreli ilk pedallar için yazılmış eski kod |
| [`pedal-simulasyonu`](https://github.com/MaliWhiteTea/PEDALSET/tree/pedal-simulasyonu) | Yeni Leonardo yazılımı, testleri ve simülasyon |
| [`alttan-kutu`](https://github.com/MaliWhiteTea/PEDALSET/tree/alttan-kutu) | Güncel 3D model, STL dosyaları ve site sayfaları |
| [`pedal-semalari`](https://github.com/MaliWhiteTea/PEDALSET/tree/pedal-semalari) | KiCad şemaları ve kartlar |

## Leonardo'ya yükleme

1. Arduino IDE'ye [Joystick kütüphanesini](https://github.com/MHeironimus/ArduinoJoystickLibrary) kur.
2. Yeni yazılım için `pedal-simulasyonu` dalını indir ve klasörün adını `PEDALSET` yap.
3. `PEDALSET.ino` dosyasını aç, kart olarak Arduino Leonardo'yu seç ve yükle.

Pedal pinleri: gaz A0, fren A1, debriyaj A2.
