#include "Kalibrasyon.h"

int16_t Kalibrasyon::pedalYolu(int16_t ham, const PedalAyari &ayar) {
  const int32_t aralik = static_cast<int32_t>(ayar.hamBasili) - ayar.hamBirakilmis;
  if (aralik == 0) return 0;  // Kalibre edilmemiş pedal basılmamış sayılır

  const int32_t yol = (static_cast<int32_t>(ham) - ayar.hamBirakilmis) * EKSEN_MAX / aralik;
  const int32_t alt = ayar.altOluBolge;
  const int32_t ust = static_cast<int32_t>(EKSEN_MAX) - ayar.ustOluBolge;
  if (yol <= alt) return 0;
  if (yol >= ust) return EKSEN_MAX;
  return static_cast<int16_t>((yol - alt) * EKSEN_MAX / (ust - alt));
}
