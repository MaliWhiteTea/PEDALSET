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

1. **Yan kulakların bağlantısı.** Asıl modelde kulağın dibi tabandaki yuvadan geçmiyor, yani kulak yerine takılamıyor. Burada kulak üstten girer, alttan iki M4x20 vida ve kulağın içindeki somunla sıkılır.
2. **Taban.** Düz 8 mm taban 600 N frende yaklaşık 4 mm bükülüyordu. İki yanına kiriş (frende 26 mm, öbürlerinde 18 mm yüksek), frende kulaklarla destek arasına bir de enine kiriş eklendi.
3. **Kulağın topuğu** 9 mm arkaya uzadı; basma dayamasının altındaki keskin iç köşe dolduruldu.
4. **Fren desteği.** Yukarı çekilen iki ön vida artık alttan gömme M4x30, tabanı ve desteği boydan boya geçip üstte somunla sıkılıyor. Somunların altına pul konmalı.

## Kablo ve vida notları

- Her sensörün üç teli birbirine sarılı geçebilir: tel 1,3 mm, demet 2,8 mm. Bütün yol 3,2 mm'lik demetle denetlendi.
- Gaz yay kulağının ve fren iticisinin vidaları M4x30 bombe başlı (ISO 7380). Silindir başlı M4 yuvaya sığmaz, yan kulağa değer. Somun sol koldaki altıgen yuvaya girer.
- Mile bilezik gerekmez: burç ve rulman yan kulağa içeriden girer, dışarı kaçmasını kulaktaki omuz, içeri kaçmasını kol önler. Mil, hazır 8x50 mm silindirik pimdir, kesilmez; iki koldaki setskurlar sıkılır.
- Mil kulakların dışına, profil vidalarının kulelerine kayamaz. Bu yüzden mil sonradan yandan sokulmaz: kulaklar, burçlar, mil ve kollar birleştirilip tabana birlikte indirilir.

## Sensör kartı

- Delikli karttan 5x6 deliklik parça kesilir (yaklaşık 12,7 x 15,2 mm, en çok 13,8 x 16).
- Dik tutulduğunda SS49E'nin bacakları alttan ikinci sıranın ortadaki üç deliğine, kablolar en alt sıraya gelir. Bacaklar 1,27 mm aralıklıdır, dıştaki ikisi açılır.
- Sensör kartın kulağa bakan yüzünde durur, etiketli yüzü mıknatıslara bakar. Önce bacaklar gevşek bırakılır, sensör kulaktaki yuvanın dibine dayanır, sonra lehimlenir. Yüzü karttan 4,5 mm önde olur; mıknatısa 4 mm kalır.
- Mil deliği kolda 8,2, burçta 8,3 mm; mıknatıs yuvası 6,2 x 3,15 mm çizildi.

## Vidalar

Tasarım eldeki vidalara göre uyarlandı (boylar başsız).

| Eldeki vida | Yeri | Adet |
|---|---|---|
| M5x25 yıldız başlı | Taban-profil 12, amortisör önü 3, kablo kanalı 2 | 17 |
| M4x20 yıldız başlı | Yan kulaklar 12, pedal yüzleri 6 | 18 |

Gaz amortisörünün ön pimi hazır 5x15 mm silindirik pimdir. İki yay kulağının kör deliklerinde durur; kulaklar birleştirilirken araya konur, sonradan yandan girmez.

Silindirik pimler genelde m6 toleranslıdır (8 mm'de 0,006-0,015 mm kalın). Baskı burçta (8,3 mm delik) sorun olmaz. Frendeki 688ZZ rulmana sıkı geçer: hesapla yaklaşık 350-1400 N ister, elle itilmez. Mengeneyle ya da çekiçle, yalnız rulmanın iç bileziğine basan bir boruyla çakılır; iki kol, ikinci rulmandan önce mile geçirilir. h8 ya da h6 toleranslı pim elle geçer.

M5x40 ve M10x30 kullanılmıyor. M10 basılan parçalar için fazla büyük; M5x40 açı bloğundaki delikler arasında 1,1 mm duvar bırakıyor.

## Dayanım kontrolü

Doğrusal sonlu eleman hesabı, dolu PLA kabulü (E 3000 MPa, akma 45 MPa). Yükler kabuldür: frende 600 N, debriyajda 300 N. Vidalar ayrı çelik parçadır; kulaklar ve destek tabana yalnız vidalardan ve basan uçlarından bağlıdır. Ağ 2,2 mm.

| Parça | En yüksek gerilme | Pay |
|---|---|---|
| Fren kolu | 23 MPa | 2,0 |
| Yan kulaklar | 23 MPa | 2,0 |
| Tabanlar | 20 MPa | 2,2 |
| Fren desteği | 16 MPa | 2,8; katmanlara dik zorlanırsa (25 MPa kabulü) 1,5 |
| Pedal yüzü | 16 MPa | 2,8 |

Değerler vida, somun ve temas kenarlarından 1,5 mm uzakta okunmuştur. Tam kenarda hesap sıfır yarıçaplı köşe yüzünden sınırsız büyür ve anlamlı değildir; 1 mm uzakta taban ve kulakta 30 MPa'ya kadar çıkar. Somun altındaki ezilme elle hesapla en çok 17 MPa.

İlk kontroldür, sertifika değildir. Darbe, yorulma, sünme ve baskı hataları hesapta yok. Taban çekmeceye doğru en çok 0,5 mm esner, boşluk 2,5 mm'dir. Gaz tabanı ayrıca çözülmedi; debriyajınkiyle aynı şekildedir ve daha az yük alır.

## Dosyalar

- `baski_sayfa.html`: baskı sayfasının kalıbı. Parça değişince `baski_paketi.py` sonrası `kucuk_resim.cjs` ile resimler yenilenir.
- `tabla/`: baskı tablası sayfası, `../BASKI_TABLASI` modülünden kopyalanır, elle değiştirme.
- `baski_inceleme.html`: baskı sayfasındaki "3D incele" penceresi; `baski_paketi.py` bunu `baski/index.html` içine koyar. STL'yi ağdan okuduğu için dosyaya çift tıklayınca değil, yayımlanan sayfada çalışır.

```bash
~/.local/share/build123d/bin/python pedal_seti.py        # model, çakışma, çekmece ve takma denetimi
~/.local/share/build123d/bin/python baski_denetimi.py    # desteksiz basılabilirlik
~/.local/share/build123d/bin/python baski_paketi.py      # baski/ klasörü: STL'ler ve liste
~/.local/share/build123d/bin/python goruntuleyici_yap.py # alttan_kutu.html
```

`dilim.json` dilimleyiciden (Creality Print 7.3, Ender-3 V3 KE, 0,2 mm) alınan süre ve ağırlıklardır.
