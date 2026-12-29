// Pedal yolunu oyuna gidecek değere çevirir. Fren ilk başta yavaş, sonra hızlı artar.
#ifndef TEPKI_EGRISI_H
#define TEPKI_EGRISI_H

#include "PedalAyari.h"

namespace TepkiEgrisi {

int16_t uygula(int16_t yol, const PedalAyari &ayar);

}  // namespace TepkiEgrisi

#endif
