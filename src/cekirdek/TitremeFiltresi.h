// Sensördeki titremeyi yumuşatır.
#ifndef TITREME_FILTRESI_H
#define TITREME_FILTRESI_H

#include "PedalAyari.h"

class TitremeFiltresi {
 public:
  void sifirla();
  int16_t isle(int16_t ham, const PedalAyari &ayar);

 private:
  int16_t ortanca(int16_t ham);

  int16_t onceki_[2] = {0, 0};
  int32_t durum_ = 0;  // Küsurat kaybolmasın diye 256 katı saklanır
  bool basladi_ = false;
};

#endif
