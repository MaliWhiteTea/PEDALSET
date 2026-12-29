// Leonardo'yu bilgisayara oyun kolu olarak tanıtır ve eksenleri gönderir.
#ifndef OYUN_KOLU_H
#define OYUN_KOLU_H

#include <stdint.h>

namespace OyunKolu {

void baslat();
void direksiyonYaz(int16_t deger);
void pedallariYaz(int16_t gaz, int16_t fren, int16_t debriyaj);
void gonder();  // Yazılan bütün değerleri tek pakette yollar

}  // namespace OyunKolu

#endif
