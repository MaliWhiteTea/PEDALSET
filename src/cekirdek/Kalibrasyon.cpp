#include "Kalibrasyon.h"

namespace {

// Değer, bırakılmıştan basılıya doğru kaç adım ilerledi (ters bağlı sensörde de artar)
int32_t ilerleme(int16_t ham, const PedalAyari &ayar) {
  const int32_t fark = static_cast<int32_t>(ham) - ayar.hamBirakilmis();
  return ayar.hamBasili() < ayar.hamBirakilmis() ? -fark : fark;
}

// Ölçüm noktalarının arasını düz çizgiyle doldurup pedalın gerçek yerini bulur.
int32_t yerBul(int32_t ilerlenen, const PedalAyari &ayar) {
  if (ilerlenen < 0) return 0;
  const int32_t aralik = ayar.olcumSayisi - 1;
  int32_t onceki = 0;
  for (int32_t i = 0; i < aralik; i++) {
    const int32_t sonraki = ilerleme(ayar.olcum[i + 1], ayar);
    if (sonraki > ilerlenen) {
      return (i * (sonraki - onceki) + ilerlenen - onceki) * EKSEN_MAX / ((sonraki - onceki) * aralik);
    }
    onceki = sonraki;
  }
  return EKSEN_MAX;
}

int32_t enCok(int32_t deger, int32_t sinir) { return deger < sinir ? deger : sinir; }

}  // namespace

int16_t Kalibrasyon::pedalYolu(int16_t ham, const PedalAyari &ayar) {
  if (ayar.olcumSayisi < 2 || ayar.olcumSayisi > EN_COK_OLCUM) return 0;
  const int32_t tamBasili = ilerleme(ayar.hamBasili(), ayar);
  if (tamBasili == 0) return 0;  // Kalibre edilmemiş pedal basılmamış sayılır

  const int32_t ilerlenen = ilerleme(ham, ayar);
  const int32_t alt = tamBasili * ayar.altOluBolge / EKSEN_MAX;
  const int32_t ust = tamBasili - tamBasili * ayar.ustOluBolge / EKSEN_MAX;
  if (ilerlenen <= alt) return 0;
  if (ilerlenen >= ust) return EKSEN_MAX;

  // Ölü bölgeden çıkınca değer sıçramaz: aradaki farkı iki kat hızla kapatır, sonra
  // pedalın gerçek yerini izler.
  constexpr int32_t EN_GENIS_UC = EKSEN_MAX / 4;
  const int32_t yer = yerBul(ilerlenen, ayar);
  const int32_t altUc = enCok(yerBul(alt, ayar), EN_GENIS_UC);
  const int32_t ustUc = enCok(EKSEN_MAX - yerBul(ust, ayar), EN_GENIS_UC);
  const int32_t kalan = EKSEN_MAX - yer;
  if (yer <= altUc) return 0;
  if (kalan <= ustUc) return EKSEN_MAX;
  if (yer < 2 * altUc) return static_cast<int16_t>(2 * (yer - altUc));
  if (kalan < 2 * ustUc) return static_cast<int16_t>(EKSEN_MAX - 2 * (kalan - ustUc));
  return static_cast<int16_t>(yer);
}
