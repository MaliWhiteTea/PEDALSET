# Alttan çekmeceli deneme

Kart kutusunun pedalların altında, iki profilin arasında durduğu deneme sürümü. `KAVRAM_PEDAL_SETI` klasöründeki asıl modelden bağımsızdır; beğenilmezse bu klasör bırakılır, asıl model olduğu gibi durur.

- 3D model: https://maliwhitetea.github.io/PEDALSET/alttan-kutu/
- Baskı parçaları: https://maliwhitetea.github.io/PEDALSET/alttan-kutu/baski/

## Çekmece

- Set 10 mm'lik altı TPU ayakla yükselir. Kutunun üstü ile taban arasında 2,5 mm, altı ile yer arasında 2,6 mm boşluk vardır.
- Çekmece profillerin iç yuvasında kayar, sağa 60 mm açılır. Kırmızı mandal kapalı tutar, durdurucu fazla çekilmesini önler.
- Kablolar çekmecenin arkasında U yapar. Açılıp kapanırken boyları değişmez; çekme kuvveti sokete değil kablo bağı köprüsüne biner.
- Ethernet soketi çekmecenin ön yüzünde, turkuaz panelin arkasındadır.

## Asıl modelden farkları

1. **Yan kulakların bağlantısı.** Asıl modelde kulağın dibi tabandaki yuvadan geçmiyor, yani kulak yerine takılamıyor. Burada kulak üstten girer, alttan iki gömme M4x20 vida ve kulağın içindeki somunla sıkılır.
2. **Taban.** Düz 8 mm taban 600 N frende yaklaşık 4 mm bükülüyordu. İki yanına kiriş eklendi (frende 26 mm, öbürlerinde 18 mm yüksek).
3. **Fren desteği.** Yukarı çekilen ön vidaların altı 4 mm yerine 9 mm.

## Dayanım kontrolü

Doğrusal sonlu eleman hesabı, dolu PLA kabulü (E 3000 MPa, akma 45 MPa). Yükler kabuldür: frende 600 N, debriyajda 300 N. İlk kontroldür, sertifika değildir; darbe, yorulma ve katman ayrılması hesapta yok.

| Parça | Yük | En yüksek gerilme | Pay |
|---|---|---|---|
| Kol (fren) | 600 N | 23 MPa | 2,0 |
| Sağ kulak (fren) | 600 N, basma dayamasında | 27 MPa | 1,7 |
| Fren tabanı ve desteği | 600 N, hepsi TPU'dan | 35 MPa, vida köşesinde nokta tepe 58 MPa | 1,3; vida köşesi hariç |
| Debriyaj tabanı | 300 N | 38 MPa (kulak omzunun köşesi) | 1,2 |
| Pedal yüzü (fren) | 600 N | 16 MPa, blok köşesinde nokta tepe 51 MPa | köşe hariç 2,8 |

Taban çekmeceye doğru en çok 0,4 mm esner, boşluk 2,5 mm'dir. Gaz tabanı ayrıca çözülmedi; debriyajınkiyle aynı şekildedir ve daha az yük alır.

## Dosyalar

```bash
~/.local/share/build123d/bin/python pedal_seti.py        # model, çakışma, çekmece ve takma denetimi
~/.local/share/build123d/bin/python baski_denetimi.py    # desteksiz basılabilirlik
~/.local/share/build123d/bin/python baski_paketi.py      # baski/ klasörü: STL'ler ve liste
~/.local/share/build123d/bin/python goruntuleyici_yap.py # alttan_kutu.html
```

`dilim.json` dilimleyiciden (Creality Print 7.3, Ender-3 V3 KE, 0,2 mm) alınan süre ve ağırlıklardır.
