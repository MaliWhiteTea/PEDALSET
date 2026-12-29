// Ham sensör değerini pedal yoluna (0 = bırakılmış, 1023 = tam basılı) çevirir.
#ifndef KALIBRASYON_H
#define KALIBRASYON_H

#include "PedalAyari.h"

namespace Kalibrasyon {

int16_t pedalYolu(int16_t ham, const PedalAyari &ayar);

}  // namespace Kalibrasyon

#endif
