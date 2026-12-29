#include "TepkiEgrisi.h"

int16_t TepkiEgrisi::uygula(int16_t yol, const PedalAyari &ayar) {
  if (ayar.egriYol <= 0 || ayar.egriYol >= EKSEN_MAX) return yol;

  if (yol <= ayar.egriYol) {
    return static_cast<int16_t>(static_cast<int32_t>(yol) * ayar.egriDeger / ayar.egriYol);
  }
  return static_cast<int16_t>(ayar.egriDeger + static_cast<int32_t>(yol - ayar.egriYol) *
                                                   (EKSEN_MAX - ayar.egriDeger) /
                                                   (EKSEN_MAX - ayar.egriYol));
}
