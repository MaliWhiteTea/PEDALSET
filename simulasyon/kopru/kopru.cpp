// Leonardo'daki pedal çekirdeğini tarayıcıya açar. Burada hesap yapılmaz.
#include "../../src/ayarlar/PedalAyarlari.h"
#include "../../src/cekirdek/PedalKanali.h"

#define DISARI(ad) extern "C" __attribute__((export_name(#ad)))

static PedalKanali kanallar[PEDAL_SAYISI];

static int16_t olcumler[EN_COK_OLCUM];
DISARI(olcumYaz) void olcumYaz(int sira, int ham) { olcumler[sira] = static_cast<int16_t>(ham); }

// Ayar dosyasındaki değerleri alır, yalnızca simülasyonda değiştirilebilenleri üzerine yazar.
// Ölçümler önce olcumYaz ile verilir.
DISARI(kur) void kur(int p, int olcumSayisi, int yumusatma, int koruma) {
  PedalAyari a = PEDAL_AYARLARI[p];
  a.olcumSayisi = static_cast<uint8_t>(olcumSayisi);
  for (int i = 0; i < olcumSayisi; i++) a.olcum[i] = olcumler[i];
  a.yumusatma = static_cast<uint8_t>(yumusatma);
  a.kopukKorumasi = koruma != 0;
  kanallar[p].ayarla(a);
}

DISARI(isle) int isle(int p, int ham) { return kanallar[p].isle(static_cast<int16_t>(ham)); }
DISARI(suzulmus) int suzulmus(int p) { return kanallar[p].suzulmusHam(); }
DISARI(kabloDurumu) int kabloDurumu(int p) { return static_cast<int>(kanallar[p].kabloDurumu()); }

// Ayar dosyasındaki değerler
DISARI(ayarHamBirakilmis) int ayarHamBirakilmis(int p) { return PEDAL_AYARLARI[p].hamBirakilmis(); }
DISARI(ayarHamBasili) int ayarHamBasili(int p) { return PEDAL_AYARLARI[p].hamBasili(); }
DISARI(ayarYumusatma) int ayarYumusatma(int p) { return PEDAL_AYARLARI[p].yumusatma; }
DISARI(ayarKoruma) int ayarKoruma(int p) { return PEDAL_AYARLARI[p].kopukKorumasi; }
DISARI(okumaAraligiMs) int okumaAraligiMs() { return OKUMA_ARALIGI_MS; }
