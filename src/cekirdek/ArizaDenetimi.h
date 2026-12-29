// Ham değere bakıp kablo kopuğunu fark eder. Pedal değerini değiştirmez.
#ifndef ARIZA_DENETIMI_H
#define ARIZA_DENETIMI_H

#include "PedalAyari.h"

enum class KabloDurumu : uint8_t {
  SAGLAM = 0,
  SUPHELI = 1,  // Aralık dışı bir okuma geldi ama henüz kesin değil
  ARIZALI = 2,
};

class ArizaDenetimi {
 public:
  void sifirla();
  KabloDurumu denetle(int16_t ham, const PedalAyari &ayar);

 private:
  // Bir anlık parazit arıza sayılmaz; temassız kablo da hemen "düzeldi" sayılmaz.
  static constexpr uint8_t ARIZA_ICIN_OKUMA = 3;
  static constexpr uint8_t DUZELME_ICIN_OKUMA = 40;

  uint8_t sayac_ = 0;
  bool arizali_ = false;
};

#endif
