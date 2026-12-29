// Direksiyon açısını AS5600 manyetik sensörden okur.
#ifndef DIREKSIYON_H
#define DIREKSIYON_H

#include <Arduino.h>

namespace Direksiyon {

void baslat();
// Okuma başarılıysa true döner ve eksen değerini (0..1023) yazar.
bool eksenOku(int &outAxis1023);

}  // namespace Direksiyon

#endif
