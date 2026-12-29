// Bir pedalın bütün işlem sırası:
//   ham değer -> arıza denetimi -> titreme filtresi -> kalibrasyon -> tepki eğrisi -> oyun
#ifndef PEDAL_KANALI_H
#define PEDAL_KANALI_H

#include "ArizaDenetimi.h"
#include "PedalAyari.h"
#include "TitremeFiltresi.h"

// OKUMA_ARALIGI_MS'de bir çağrılmalıdır; filtre ve arıza süreleri buna göredir.
constexpr uint8_t OKUMA_ARALIGI_MS = 5;

class PedalKanali {
 public:
  void ayarla(const PedalAyari &ayar);
  int16_t isle(int16_t ham);

  KabloDurumu kabloDurumu() const { return kablo_; }
  int16_t suzulmusHam() const { return suzulmus_; }
  const PedalAyari &ayar() const { return ayar_; }

 private:
  PedalAyari ayar_ = {};
  ArizaDenetimi denetim_;
  TitremeFiltresi filtre_;
  KabloDurumu kablo_ = KabloDurumu::SAGLAM;
  int16_t suzulmus_ = 0;
  int16_t cikis_ = 0;
};

#endif
