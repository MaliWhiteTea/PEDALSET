#include "TitremeFiltresi.h"

void TitremeFiltresi::sifirla() { basladi_ = false; }

// Son üç okumanın ortancası: tek seferlik sıçramaları tamamen siler.
int16_t TitremeFiltresi::ortanca(int16_t c) {
  const int16_t a = onceki_[0], b = onceki_[1];
  onceki_[0] = b;
  onceki_[1] = c;
  const int16_t kucuk = a < b ? a : b;
  const int16_t buyuk = a < b ? b : a;
  if (c < kucuk) return kucuk;
  if (c > buyuk) return buyuk;
  return c;
}

int16_t TitremeFiltresi::isle(int16_t ham, const PedalAyari &ayar) {
  if (ayar.yumusatma == 0) {
    basladi_ = false;
    return ham;
  }
  if (!basladi_) {
    onceki_[0] = onceki_[1] = ham;
    durum_ = static_cast<int32_t>(ham) * 256;
    basladi_ = true;
    return ham;
  }

  const int32_t fark = static_cast<int32_t>(ortanca(ham)) * 256 - durum_;
  const int32_t buyukluk = fark < 0 ? -fark : fark;
  // Küçük oynama titremedir, yavaş izlenir. Büyük oynama ayaktır, hemen izlenir.
  const uint8_t kuvvet = buyukluk > static_cast<int32_t>(ayar.hizliEsik) * 256 ? 1 : ayar.yumusatma;
  durum_ += fark / (static_cast<int32_t>(1) << kuvvet);
  return static_cast<int16_t>((durum_ + 128) / 256);
}
