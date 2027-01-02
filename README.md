# PEDALSET

3D baskıyla evde yapılan sim yarış pedal seti: gaz, fren ve debriyaj. Pedalların konumunu hall sensörler okur, Arduino Leonardo bilgisayara oyun kolu olarak bildirir.

**[Siteyi aç](https://maliwhitetea.github.io/PEDALSET/)**: 3D model, parça listesi, baskı tablası, simülasyon ve alışveriş listesi.

[![Pedal seti 3D modeli](https://maliwhitetea.github.io/PEDALSET/resim/model.jpg)](https://maliwhitetea.github.io/PEDALSET/alttan-kutu/)

## Durum

| Bölüm | Durum |
|---|---|
| Mekanik | Tasarım hazır, ilk baskı yapılmadı. Bazı parçalar ölçü bekliyor |
| Elektronik | Şemalar ve kartlar çizildi, henüz yapılmadı |
| Yazılım | Yeni sürüm derleniyor ve simülasyonda çalışıyor, gerçek kartta denenmedi |

## Depoda ne var

| Klasör | İçinde ne var |
|---|---|
| [`KAVRAM_ALTTAN_KUTU`](KAVRAM_ALTTAN_KUTU) | Güncel 3D model ve basılacak STL dosyaları (`baski`) |
| [`BASKI_TABLASI`](BASKI_TABLASI) | Parçaları tablada gösteren sayfanın ortak kodu |
| [`SITE`](SITE) | Sitenin ana sayfası ve alışveriş listesi |
| `KAVRAM_PEDAL_SETI`, `KAVRAM_FREN` | Eski modeller, bunları basma |
| `PEDALSET.ino` ve yanındaki kodlar | Potansiyometreli ilk pedallar için yazılmış eski kod |

Henüz ana dala alınmayanlar:

| Dal | İçinde ne var |
|---|---|
| [`pedal-simulasyonu`](https://github.com/MaliWhiteTea/PEDALSET/tree/pedal-simulasyonu) | Yeni Leonardo yazılımı, testleri ve simülasyon |
| [`pedal-semalari`](https://github.com/MaliWhiteTea/PEDALSET/tree/pedal-semalari) | KiCad şemaları ve kartlar |

## Leonardo'ya yükleme

1. Arduino IDE'ye [Joystick kütüphanesini](https://github.com/MHeironimus/ArduinoJoystickLibrary) kur.
2. Yeni yazılım için `pedal-simulasyonu` dalını indir ve klasörün adını `PEDALSET` yap.
3. `PEDALSET.ino` dosyasını aç, kart olarak Arduino Leonardo'yu seç ve yükle.

Pedal pinleri: gaz A0, fren A1, debriyaj A2.
