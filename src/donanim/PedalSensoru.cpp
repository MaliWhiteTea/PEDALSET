#include "PedalSensoru.h"

#include <Arduino.h>

namespace {
constexpr uint8_t PINLER[PEDAL_SAYISI] = {A0, A1, A2};  // Gaz, fren, debriyaj
}

void PedalSensoru::baslat() {
  for (uint8_t pin : PINLER) pinMode(pin, INPUT);
}

int16_t PedalSensoru::hamOku(PedalNo pedal) { return analogRead(PINLER[pedal]); }
