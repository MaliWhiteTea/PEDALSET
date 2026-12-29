// Pedal sensörünü okur. Yazılımın geri kalanı sensörün ne olduğunu bilmez.
//
// Potansiyometre de SS49E hall sensör de analog gerilim verir, ikisi de bu dosyayla
// çalışır; yalnızca PedalAyarlari.h içindeki ham değerler değişir. Başka tür bir sensöre
// geçilirse yalnızca PedalSensoru.cpp değişir.
#ifndef PEDAL_SENSORU_H
#define PEDAL_SENSORU_H

#include "../cekirdek/PedalAyari.h"

namespace PedalSensoru {

void baslat();
int16_t hamOku(PedalNo pedal);  // 0..1023

}  // namespace PedalSensoru

#endif
