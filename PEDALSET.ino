// Ana program: parçaları sırayla çağırır, hesap yapmaz.
//   src/ayarlar   kalibrasyon ve bütün sayılar
//   src/cekirdek  pedal hesabı (simülasyonla ortak)
//   src/donanim   sensör, oyun kolu, direksiyon, seri port
#include <Joystick.h>
#include <Wire.h>

#include "src/ayarlar/PedalAyarlari.h"
#include "src/cekirdek/PedalKanali.h"
#include "src/donanim/Direksiyon.h"
#include "src/donanim/OyunKolu.h"
#include "src/donanim/PedalSensoru.h"
#include "src/donanim/SeriRapor.h"

PedalKanali pedallar[PEDAL_SAYISI];
unsigned long sonOkuma = 0;

void setup() {
  Wire.begin();
  Direksiyon::baslat();
  PedalSensoru::baslat();
  SeriRapor::baslat();
  OyunKolu::baslat();
  for (uint8_t i = 0; i < PEDAL_SAYISI; i++) pedallar[i].ayarla(PEDAL_AYARLARI[i]);
}

void loop() {
  if (millis() - sonOkuma < OKUMA_ARALIGI_MS) return;
  sonOkuma = millis();

  int16_t ham[PEDAL_SAYISI], cikis[PEDAL_SAYISI];
  for (uint8_t i = 0; i < PEDAL_SAYISI; i++) {
    ham[i] = PedalSensoru::hamOku(static_cast<PedalNo>(i));
    cikis[i] = pedallar[i].isle(ham[i]);
  }
  OyunKolu::pedallariYaz(cikis[GAZ], cikis[FREN], cikis[DEBRIYAJ]);

  int direksiyon;
  if (Direksiyon::eksenOku(direksiyon)) OyunKolu::direksiyonYaz(direksiyon);

  OyunKolu::gonder();
  SeriRapor::yaz(ham, cikis);
}
