# PEDALSET
DIY PEDAL SETİ

3D Modeller İlge İpek Videosundan Alınmıştır.

## Yazılım

| Klasör | İşi |
|---|---|
| `PEDALSET.ino` | Ana program, parçaları sırayla çağırır |
| `src/ayarlar` | Kalibrasyon ve bütün sayılar. **Ayar için yalnızca burası değişir** |
| `src/cekirdek` | Pedal hesabı: arıza denetimi, titreme filtresi, kalibrasyon, tepki eğrisi. Simülasyon da bunu kullanır |
| `src/donanim` | Pedal sensörü, direksiyon, oyun kolu, seri rapor |
| `testler` | Pedal hesabının testleri: `sh testler/calistir.sh` |
| `simulasyon` | 3D pedal simülasyonu, `pedal_simulasyonu.html` çift tıkla açılır |

Leonardo'ya yüklemek için Arduino IDE'de [Joystick kütüphanesi](https://github.com/MHeironimus/ArduinoJoystickLibrary) 2.1.1 kurulu olmalı.
