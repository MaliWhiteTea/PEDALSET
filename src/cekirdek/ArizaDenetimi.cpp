#include "ArizaDenetimi.h"

void ArizaDenetimi::sifirla() {
  sayac_ = 0;
  arizali_ = false;
}

KabloDurumu ArizaDenetimi::denetle(int16_t ham, const PedalAyari &ayar) {
  const bool aralikDisi = ham < ayar.arizaAlt || ham > ayar.arizaUst;

  // Mevcut kararı bozan okumaları art arda say; yeterince gelirse kararı değiştir.
  if (aralikDisi == arizali_) {
    sayac_ = 0;
  } else if (++sayac_ >= (arizali_ ? DUZELME_ICIN_OKUMA : ARIZA_ICIN_OKUMA)) {
    arizali_ = aralikDisi;
    sayac_ = 0;
  }

  if (arizali_) return KabloDurumu::ARIZALI;
  return aralikDisi ? KabloDurumu::SUPHELI : KabloDurumu::SAGLAM;
}
