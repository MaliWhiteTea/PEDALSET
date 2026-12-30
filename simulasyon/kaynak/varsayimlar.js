// Gerçekte ölçülmemiş ya da mağaza/katalog bilgisinden alınmış değerler.
// Sayfadaki "Hangi değerler varsayım?" listesi de buradan üretilir.
const V = (deger, birim, ad, not) => ({ deger, birim, ad, not });

export const VARSAYIM = {
  miknatisBr: V(1.2, 'T', 'Mıknatıs gücü (N35)', 'varsayım, mıknatıs henüz seçilmedi'),
  hallDuyarlilik: V(1.4, 'mV/G', 'SS49E duyarlılığı', 'katalog değeri, ölçülmedi'),
  hallEnAz: V(1.0, 'V', 'SS49E en düşük çıkış', 'yaklaşık, ölçülmedi'),
  hallEnCok: V(4.0, 'V', 'SS49E en yüksek çıkış', 'yaklaşık, ölçülmedi'),
  hallBeslemesiz: V(0.3, 'V', 'Beslemesi kopan SS49E', 'varsayım, denenmeli'),
  potDirenci: V(10, 'kΩ', 'Potansiyometre direnci', 'varsayım, ölçülmedi'),
  titreme: V(3, 'birim', 'Başlangıçtaki titreme (±)', 'varsayım, gerçek devrede ölçülecek'),
};

// 3D modelin tasarım ölçüleri (KAVRAM_ALTTAN_KUTU/pedal_seti.py)
export const TASARIM = { miknatisCap: 6, miknatisBoy: 3, miknatisYaricap: 28, sensorBoslugu: 4 };

// Filtre kartı (KICAD/FILTRE_KARTI)
export const KART = { besleme: 5, yukariDirenc: 100e3, kondansator: 100e-9 };
