# Pedal simülasyonu

`pedal_simulasyonu.html` dosyasına çift tıkla. İnternet ya da kurulum gerekmez.

Pedal hesabı **Leonardo'daki C++ kodunun aynısıdır** (`../src/cekirdek`), WebAssembly'ye derlenip sayfaya gömülür. Sensör ve kablo hesapla taklit edilir.

    ayak -> pedal açısı -> sensör gerilimi -> kablo ve filtre kartı -> ham değer -> [Leonardo'nun kodu] -> oyun

| Dosya | İşi |
|---|---|
| `kaynak/ana.js` | Parçaları birleştirir, her karede sırayla çalıştırır |
| `kaynak/ayak.js` | Tuşlar, tıklama ve gösteri: pedala kim basıyor |
| `kaynak/xbox-kolu.js` | Geçici: Xbox kolunun tetiklerini pedal yerine kullanır. Nasıl kaldırılacağı dosyanın başında |
| `kaynak/sensorler.js` | Açıdan gerilime: hall sensör ve potansiyometre |
| `kaynak/kablo.js` | Titreme, kopuk ve temassız kablo |
| `kaynak/yazilim.js`, `kopru/kopru.cpp` | Leonardo kodunu tarayıcıya bağlar |
| `kaynak/simulasyon.js` | Zinciri 5 ms'de bir yürütür |
| `kaynak/varsayimlar.js` | **Ölçülmemiş bütün değerler** |
| `kaynak/sahne3b.js`, `kinematik.js` | 3D görünüm ve hareket |
| `kaynak/panel.js`, `grafik.js`, `araba.js` | Sağ panel, grafik, örnek araba |
| `model/parcalar.json` | `fren-kavrami` dalındaki `KAVRAM_PEDAL_SETI/pedal_seti.py` çıktısının kopyası. Model değişince yeniden kopyalanmalı |

Kod ya da ayar değişince sayfayı yenilemek için (Node.js, clang ve Rust gerekir):

    npm install
    npm test
    npm run derle

## Gösteremediği şeyler

Bilgisayarın Leonardo'yu oyun kolu olarak görmesi, pedalın ayaktaki hissi, parçaların dayanımı. Sensör değerleri hesaptır, gerçek pedalda kalibrasyon yeniden yapılmalıdır.
