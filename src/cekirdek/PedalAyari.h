// Bir pedalın bütün ayarları. Sayıların kendisi src/ayarlar/PedalAyarlari.h içindedir.
//
// src/cekirdek klasöründe Arduino'ya özel hiçbir şey yoktur. Aynı dosyalar hem
// Leonardo'da hem de tarayıcıdaki simülasyonda çalışır.
#ifndef PEDAL_AYARI_H
#define PEDAL_AYARI_H

#include <stdint.h>

constexpr int16_t EKSEN_MAX = 1023;  // Oyuna giden en büyük değer
constexpr int16_t HAM_MAX = 1023;    // Sensörden okunabilen en büyük değer

enum PedalNo : uint8_t { GAZ = 0, FREN = 1, DEBRIYAJ = 2, PEDAL_SAYISI = 3 };

struct PedalAyari {
  // Kalibrasyon: sensörün iki uçta verdiği ham değer. Basınca değer düşüyorsa
  // birakilmis > basili olur; ters bağlı sensörde ikisi yer değiştirir.
  int16_t hamBirakilmis;
  int16_t hamBasili;

  // Uçlardaki ölü bölge (0..1023 ölçeğinde). Titreme uçlarda 0'ı ve tam basmayı bozmasın.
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
};

#endif
