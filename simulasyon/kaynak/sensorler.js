// Pedal konumundan (0 = bırakılmış, 1 = tam basılı) sensörün gerilimini hesaplar.
// Yeni bir sensör denemek için SENSORLER listesine bir parça eklemek yeterlidir.
import { KART, TASARIM, VARSAYIM } from './varsayimlar.js';

const RAD = Math.PI / 180;
export const HAM_MAX = 1023;
export const voltHam = (volt) => Math.max(0, Math.min(HAM_MAX, Math.round((volt / KART.besleme) * HAM_MAX)));

// Disk mıknatısın, ekseninden `yan` mm kaçık ve yüzünden `uzak` mm ötedeki eksenel alanı (gauss).
// İki ucu yüklü disk sayılır ve disk küçük parçalara bölünerek toplanır.
function miknatisAlani(yan, uzak) {
  const { miknatisCap, miknatisBoy } = TASARIM;
  const R = miknatisCap / 2, HALKA = 12, DILIM = 24;
  let toplam = 0;
  for (let i = 0; i < HALKA; i++) {
    const r = ((i + 0.5) * R) / HALKA, alan = (r * (R / HALKA) * 2 * Math.PI) / DILIM;
    for (let j = 0; j < DILIM; j++) {
      const t = ((j + 0.5) * 2 * Math.PI) / DILIM;
      const d2 = (yan - r * Math.cos(t)) ** 2 + (r * Math.sin(t)) ** 2;
      const uc = (z) => z / (d2 + z * z) ** 1.5;
      toplam += alan * (uc(uzak) - uc(uzak + miknatisBoy));
    }
  }
  return ((VARSAYIM.miknatisBr.deger * 1e4) / (4 * Math.PI)) * toplam;
}

// Bırakılmışken S, tam basılıyken N mıknatısı tam sensörün karşısındadır.
function hallGerilimi(konum, strok) {
  const yan = (derece) => 2 * TASARIM.miknatisYaricap * Math.sin((Math.abs(derece) * RAD) / 2);
  const gauss = miknatisAlani(yan(konum * strok), TASARIM.sensorBoslugu)
    - miknatisAlani(yan((1 - konum) * strok), TASARIM.sensorBoslugu);
  const volt = KART.besleme / 2 + (gauss * VARSAYIM.hallDuyarlilik.deger) / 1000;
  return Math.max(VARSAYIM.hallEnAz.deger, Math.min(VARSAYIM.hallEnCok.deger, volt));
}

// Hesap ağır olduğu için pedal başına bir kez tabloya yazılır.
function tablola(islev, ADIM = 400) {
  const tablo = Float64Array.from({ length: ADIM + 1 }, (_, i) => islev(i / ADIM));
  return (konum) => {
    const x = Math.max(0, Math.min(1, konum)) * ADIM, i = Math.min(ADIM - 1, Math.floor(x));
    return tablo[i] + (tablo[i + 1] - tablo[i]) * (x - i);
  };
}

// Her sensör: gerilim(konum), 5V'u kopunca verdiği gerilim, kalibrasyon uçları ve
// pedal eşit aralıklarla basılırken ölçülecek ham değerler
export const SENSORLER = {
  hall: {
    ad: 'Hall sensör (SS49E)',
    olustur({ strok }) {
      const gerilim = tablola((k) => hallGerilimi(k, strok));
      return {
        gerilim,
        beslemesizGerilim: () => VARSAYIM.hallBeslemesiz.deger,
        uclar: [voltHam(gerilim(0)), voltHam(gerilim(1))],
        olcumler: Array.from({ length: 11 }, (_, i) => voltHam(gerilim(i / 10))),
      };
    },
  },
  pot: {
    ad: 'Potansiyometre (eldeki)',
    // Uçlar eski pedallarda gerçekten ölçülen kalibrasyondur; araları düz çizgi sayılır.
    olustur({ potUclar: [birakilmis, basili] }) {
      const oran = (k) => (birakilmis + (basili - birakilmis) * k) / HAM_MAX;
      return {
        gerilim: (k) => oran(k) * KART.besleme,
        // Alt direnç, karttaki yukarı çeken dirençle gerilim bölücü oluşturur
        beslemesizGerilim: (k) => {
          const alt = oran(k) * VARSAYIM.potDirenci.deger * 1000;
          return (KART.besleme * alt) / (alt + KART.yukariDirenc);
        },
        uclar: [birakilmis, basili],
        olcumler: [birakilmis, basili],
      };
    },
  },
};
