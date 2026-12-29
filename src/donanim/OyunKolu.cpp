#include "OyunKolu.h"

#include <Joystick.h>

#include "../cekirdek/PedalAyari.h"

namespace {
// X: direksiyon. Pedallar ayrı HID kullanımları: Accelerator (gaz), Brake (fren),
// Throttle simgesi (debriyaj). Windows'ta genelde 0'dan başlayan üç ayrı kaydırıcı.
Joystick_ kol(JOYSTICK_DEFAULT_REPORT_ID, JOYSTICK_TYPE_GAMEPAD,
              0, 0,                              // düğme, şapka
              true, false, false,                // X, Y, Z
              false, false, false,               // Rx, Ry, Rz
              false, true, true, true, false);   // dümen, throttle, gaz, fren, direksiyon
}  // namespace

void OyunKolu::baslat() {
  kol.setXAxisRange(0, EKSEN_MAX);
  kol.setThrottleRange(0, EKSEN_MAX);
  kol.setAcceleratorRange(0, EKSEN_MAX);
  kol.setBrakeRange(0, EKSEN_MAX);
  kol.begin(false);  // Değerler gonder() ile toplu gider
}

void OyunKolu::direksiyonYaz(int16_t deger) { kol.setXAxis(deger); }

void OyunKolu::pedallariYaz(int16_t gaz, int16_t fren, int16_t debriyaj) {
  kol.setAccelerator(gaz);
  kol.setBrake(fren);
  kol.setThrottle(debriyaj);
}

void OyunKolu::gonder() { kol.sendState(); }
