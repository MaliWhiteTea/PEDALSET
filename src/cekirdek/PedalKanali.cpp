#include "PedalKanali.h"

#include "Kalibrasyon.h"
#include "TepkiEgrisi.h"

void PedalKanali::ayarla(const PedalAyari &ayar) {
  ayar_ = ayar;
  denetim_.sifirla();
  filtre_.sifirla();
  kablo_ = KabloDurumu::SAGLAM;
  suzulmus_ = ayar.hamBirakilmis();
  cikis_ = 0;
}

int16_t PedalKanali::isle(int16_t ham) {
  kablo_ = denetim_.denetle(ham, ayar_);

  if (ayar_.kopukKorumasi && kablo_ != KabloDurumu::SAGLAM) {
    if (kablo_ == KabloDurumu::ARIZALI) {
      filtre_.sifirla();
      cikis_ = 0;
    }
    return cikis_;  // Şüpheliyken son değer korunur
  }

  suzulmus_ = filtre_.isle(ham, ayar_);
  cikis_ = TepkiEgrisi::uygula(Kalibrasyon::pedalYolu(suzulmus_, ayar_), ayar_);
  return cikis_;
}
