// Bir pedalın bütün ayarları. Sayıların kendisi src/ayarlar/PedalAyarlari.h içindedir.
//
// src/cekirdek klasöründe Arduino'ya özel hiçbir şey yoktur. Aynı dosyalar hem
// Leonardo'da hem de tarayıcıdaki simülasyonda çalışır.
#ifndef PEDAL_AYARI_H
#define PEDAL_AYARI_H

#include <stdint.h>

constexpr int16_t EKSEN_MAX = 1023;  // Oyuna giden en büyük değer
constexpr int16_t HAM_MAX = 1023;    // Sensörden okunabilen en büyük değer

constexpr uint8_t EN_COK_OLCUM = 11;  // Her %10'da bir ölçüm

enum PedalNo : uint8_t { GAZ = 0, FREN = 1, DEBRIYAJ = 2, PEDAL_SAYISI = 3 };

struct PedalAyari {
  // Kalibrasyon: pedal eşit aralıklarla basılırken okunan ham değerler. İlki bırakılmış,
  // sonuncusu tam basılıdır. 2 ölçüm düz çizgi demektir, 11 ölçüm her %10'da bir.
  uint8_t olcumSayisi;
  int16_t olcum[EN_COK_OLCUM];

  // Uçlardaki ölü bölge (sensörün toplam değişiminin 1023'te kaçı). Titreme uçlarda
  // 0'ı ve tam basmayı bozmasın.
  int16_t altOluBolge;
  int16_t ustOluBolge;

  // Tepki eğrisi: pedal yolu egriYol iken oyuna egriDeger gider. egriYol = 0 ise düz çizgi.
  int16_t egriYol;
  int16_t egriDeger;

  // Titreme filtresi: 0 kapalı, büyüdükçe daha yumuşak (en çok 5).
  // Değişim hizliEsik'ten büyükse filtre hızlanır, pedal gecikmez.
  uint8_t yumusatma;
  int16_t hizliEsik;

  // Ham değer bu aralığın dışındaysa kablo sorunu var sayılır.
  int16_t arizaAlt;
  int16_t arizaUst;
  // true: kablo sorununda pedal "basılmamış" sayılır. false: yalnızca haber verilir.
  bool kopukKorumasi;

  constexpr int16_t hamBirakilmis() const { return olcum[0]; }
  constexpr int16_t hamBasili() const { return olcum[olcumSayisi - 1]; }
};

#endif
