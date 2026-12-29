#include "SeriRapor.h"

#include <Arduino.h>

namespace {
constexpr unsigned long YAZMA_ARALIGI_MS = 100;
const char *const PEDAL_ADI[PEDAL_SAYISI] = {"gaz", "fren", "debriyaj"};
unsigned long sonYazma = 0;
}  // namespace

void SeriRapor::baslat() { Serial.begin(115200); }

void SeriRapor::yaz(const int16_t (&ham)[PEDAL_SAYISI], const int16_t (&cikis)[PEDAL_SAYISI]) {
  if (millis() - sonYazma < YAZMA_ARALIGI_MS) return;
  sonYazma = millis();
  for (uint8_t i = 0; i < PEDAL_SAYISI; i++) {
    Serial.print(PEDAL_ADI[i]);
    Serial.print(F(" ham:"));
    Serial.print(ham[i]);
    Serial.print(F(" oyun:"));
    Serial.print(cikis[i]);
    Serial.print(i + 1 < PEDAL_SAYISI ? F("  ") : F("\n"));
  }
}
