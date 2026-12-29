// Kalibrasyon için ham ve işlenmiş değerleri Seri Monitör'e yazar.
#ifndef SERI_RAPOR_H
#define SERI_RAPOR_H

#include "../cekirdek/PedalAyari.h"

namespace SeriRapor {

void baslat();
void yaz(const int16_t (&ham)[PEDAL_SAYISI], const int16_t (&cikis)[PEDAL_SAYISI]);

}  // namespace SeriRapor

#endif
