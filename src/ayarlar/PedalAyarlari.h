// AYAR DOSYASI: pedalların bütün sayıları burada. Kalibrasyon için başka dosyaya dokunma.
//
// Kalibrasyon: Arduino IDE'de Seri Monitör'ü aç (115200). Pedal bırakılmışken ve tam
// basılıyken görünen ham değerleri aşağıya yaz.
//
// DİKKAT: Bu ham değerler eski pedallardaki potansiyometrelerden, filtre kartı takılmadan
// ölçüldü. Kart takılınca ya da hall sensöre geçilince yeniden ölçülmeli.
#ifndef PEDAL_AYARLARI_H
#define PEDAL_AYARLARI_H

#include "../cekirdek/PedalAyari.h"

// Kablo koparsa pedal "basılmamış" sayılsın mı? Üç pedal için ortak.
constexpr bool KOPUK_KORUMASI = false;

constexpr PedalAyari PEDAL_AYARLARI[PEDAL_SAYISI] = {
    // bırakılmış, basılı, ölü bölge alt/üst, eğri yol/değer, yumuşatma, hızlı eşik, arıza alt/üst, koruma
    /* GAZ      */ {960, 596, 10, 10, 0, 0, 4, 12, 150, 1010, KOPUK_KORUMASI},
    /* FREN     */ {710, 305, 10, 10, 437, 120, 4, 12, 150, 1010, KOPUK_KORUMASI},
    /* DEBRIYAJ */ {595, 265, 10, 10, 0, 0, 4, 12, 150, 1010, KOPUK_KORUMASI},
};

#endif
