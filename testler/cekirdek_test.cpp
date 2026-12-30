// Çekirdeğin bilgisayarda çalışan testleri:  sh testler/calistir.sh
#include <cstdio>
#include <cstdlib>
#include <initializer_list>

#include "../src/ayarlar/PedalAyarlari.h"
#include "../src/cekirdek/Kalibrasyon.h"
#include "../src/cekirdek/PedalKanali.h"

static int hata = 0;
#define BEKLE(kosul, ...) \
  do { if (!(kosul)) { hata++; printf("HATA %d: ", __LINE__); printf(__VA_ARGS__); puts(""); } } while (0)

// --- Yeniden düzenlemeden önceki pedals.cpp hesabı (karşılaştırma için) ---
static long map_(long x, long a, long b, long c, long d) { return (x - a) * (d - c) / (b - a) + c; }
static int sinir(long v) { return v < 0 ? 0 : v > 1023 ? 1023 : (int)v; }
static int eskiHesap(int p, int ham) {
  if (p == GAZ) return sinir(map_(ham, 960, 596, 0, 1023));
  if (p == DEBRIYAJ) return sinir(map_(ham, 595, 265, 0, 1023));
  return ham >= 537 ? sinir(map_(ham, 710, 537, 0, 120)) : sinir(map_(ham, 537, 305, 120, 1023));
}

static PedalAyari yalin(int p) {  // filtresiz, ölü bölgesiz
  PedalAyari a = PEDAL_AYARLARI[p];
  a.altOluBolge = a.ustOluBolge = 0;
  a.yumusatma = 0;
  a.kopukKorumasi = false;
  return a;
}

static void eskiKodlaAyni() {
  int enBuyuk[3] = {0, 0, 0};
  for (int p = 0; p < 3; p++) {
    PedalKanali k;
    k.ayarla(yalin(p));
    for (int ham = 0; ham <= 1023; ham++) {
      const int f = abs(k.isle(ham) - eskiHesap(p, ham));
      if (f > enBuyuk[p]) enBuyuk[p] = f;
    }
  }
  printf("eski koda göre en büyük fark: gaz %d, fren %d, debriyaj %d\n", enBuyuk[0], enBuyuk[1], enBuyuk[2]);
  BEKLE(enBuyuk[GAZ] == 0 && enBuyuk[DEBRIYAJ] == 0, "gaz/debriyaj değişti");
  BEKLE(enBuyuk[FREN] <= 3, "fren değişti");
}

static void uclarVeYon() {
  for (int p = 0; p < 3; p++) {
    PedalKanali k;
    k.ayarla(PEDAL_AYARLARI[p]);
    const PedalAyari &a = PEDAL_AYARLARI[p];
    int once = -1;
    for (int ham = a.hamBirakilmis(); ham >= a.hamBasili(); ham--) {
      int v = 0;
      for (int i = 0; i < 80; i++) v = k.isle(ham);
      BEKLE(v >= once, "basarken azaldı p=%d ham=%d", p, ham);
      if (ham == a.hamBirakilmis()) BEKLE(v == 0, "bırakılmışken %d", v);
      once = v;
    }
    BEKLE(once == 1023, "tam basılıyken %d", once);
  }
  PedalAyari ters = yalin(GAZ);
  ters.olcum[0] = 200;
  ters.olcum[1] = 800;
  BEKLE(Kalibrasyon::pedalYolu(200, ters) == 0 && Kalibrasyon::pedalYolu(800, ters) == 1023 &&
            abs(Kalibrasyon::pedalYolu(500, ters) - 511) <= 1, "ters yönlü sensör");
  ters.olcum[1] = 200;
  BEKLE(Kalibrasyon::pedalYolu(500, ters) == 0, "kalibresiz pedal");
}

// Uçlarda düzleşen hall benzeri ölçümler, iki yönde de
static void egriSensor() {
  for (bool ters : {false, true}) {
    PedalAyari a = PEDAL_AYARLARI[GAZ];
    const int16_t olcum[] = {818, 818, 746, 653, 572, 511, 451, 370, 277, 206, 205};
    a.olcumSayisi = 11;
    for (int i = 0; i < 11; i++) a.olcum[i] = static_cast<int16_t>(ters ? 1023 - olcum[i] : olcum[i]);
    auto yol = [&](int ham) { return Kalibrasyon::pedalYolu(static_cast<int16_t>(ters ? 1023 - ham : ham), a); };
    for (int i = 3; i <= 7; i++) BEKLE(abs(yol(olcum[i]) - i * 1023 / 10) <= 1, "nokta %d: %d", i, yol(olcum[i]));
    BEKLE(yol(818) == 0 && yol(813) == 0 && yol(1000) == 0, "bırakılmışken basılı");
    BEKLE(yol(205) == 1023 && yol(210) == 1023 && yol(100) == 1023, "tam basılmıyor");
    int once = 0;
    for (int ham = 830; ham >= 190; ham--) {
      const int v = yol(ham);
      BEKLE(v >= once && v - once <= 12, "sıçrama ham=%d: %d -> %d", ham, once, v);
      once = v;
    }
    a.olcum[1] = static_cast<int16_t>(a.olcum[1] + (ters ? -2 : 2));  // Ölçüm hatası: sıra bozuk
    for (int ham = 830, o = 0; ham >= 190; ham--) { BEKLE(yol(ham) >= o, "bozuk ölçümde azaldı"); o = yol(ham); }
  }
}

static void titreme() {
  srand(1);
  PedalKanali k;
  k.ayarla(PEDAL_AYARLARI[GAZ]);
  int enAz = 9999, enCok = -1, hamAz = 9999, hamCok = -1;
  for (int i = 0; i < 4000; i++) {
    const int ham = 778 + rand() % 13 - 6;
    const int v = k.isle(ham), h = Kalibrasyon::pedalYolu(ham, PEDAL_AYARLARI[GAZ]);
    if (i < 200) continue;
    enAz = v < enAz ? v : enAz; enCok = v > enCok ? v : enCok;
    hamAz = h < hamAz ? h : hamAz; hamCok = h > hamCok ? h : hamCok;
  }
  printf("titreme: filtresiz %d, filtreli %d birim\n", hamCok - hamAz, enCok - enAz);
  BEKLE((enCok - enAz) * 2 < hamCok - hamAz, "filtre yetersiz");

  // Ani basış: %90'a varış süresi
  k.ayarla(PEDAL_AYARLARI[GAZ]);
  for (int i = 0; i < 50; i++) k.isle(960);
  int adim = 0;
  while (k.isle(596) < 920 && adim < 1000) adim++;
  printf("ani basış %%90: %d ms\n", (adim + 1) * OKUMA_ARALIGI_MS);
  BEKLE((adim + 1) * OKUMA_ARALIGI_MS <= 50, "filtre geciktiriyor");
}

static void kopukKablo() {
  PedalAyari a = PEDAL_AYARLARI[FREN];
  a.kopukKorumasi = false;
  PedalKanali k;
  k.ayarla(a);
  for (int i = 0; i < 100; i++) k.isle(30);
  BEKLE(k.isle(30) == 1023 && k.kabloDurumu() == KabloDurumu::ARIZALI, "korumasız: tam basılı ve haber");

  a.kopukKorumasi = true;
  for (int kopuk : {30, 1023}) {
    k.ayarla(a);
    int once = 0;
    for (int i = 0; i < 100; i++) once = k.isle(500);
    int enCok = 0, v = 0;
    for (int i = 0; i < 100; i++) { v = k.isle(kopuk); enCok = v > enCok ? v : enCok; }
    BEKLE(v == 0 && enCok <= once, "korumalı kopma %d: son %d, en çok %d", kopuk, v, enCok);
    k.isle(500);
    BEKLE(k.isle(500) == 0, "hemen düzeldi sayıldı");
    for (int i = 0; i < 100; i++) v = k.isle(500);
    BEKLE(v == once, "düzelince geri gelmedi: %d / %d", v, once);
  }
  // Tek okumalık parazit pedalı oynatmamalı
  k.ayarla(a);
  int once = 0;
  for (int i = 0; i < 100; i++) once = k.isle(500);
  BEKLE(k.isle(0) == once && k.isle(500) == once, "tek parazit pedalı oynattı");
}

int main() {
  eskiKodlaAyni();
  uclarVeYon();
  egriSensor();
  titreme();
  kopukKablo();
  puts(hata ? "BAŞARISIZ" : "hepsi geçti");
  return hata != 0;
}
