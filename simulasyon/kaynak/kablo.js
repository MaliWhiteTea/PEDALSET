// Sensör ile Leonardo arasındaki kabloyu ve filtre kartını taklit eder:
// titreme, kopuk kablo, temassızlık ve karttaki 100k direncin etkisi.
import { KART } from './varsayimlar.js';
import { HAM_MAX, voltHam } from './sensorler.js';

export const KABLO_HALLERI = {
  saglam: 'Sağlam',
  sinyal: 'Sinyal kablosu kopuk',
  besleme: '5V kablosu kopuk',
  toprak: 'GND kablosu kopuk',
  temassiz: 'Temassız sinyal kablosu',
};

// Ortalaması 0 olan, en çok ±1 civarında gezen gürültü
const gurultu = () => (Math.random() + Math.random() + Math.random()) / 1.5 - 1;

export class Kablo {
  hal = 'saglam';
  titreme = 0;
  #girisVolt = null;
  #temasVar = true;

  // Bir okuma adımı: sensörden Leonardo'nun gördüğü ham değere
  oku(sensor, konum, dtMs) {
    if (this.hal === 'temassiz') {
      if (Math.random() < dtMs / 120) this.#temasVar = !this.#temasVar;
    } else this.#temasVar = true;

    // Sinyal ya da GND kopunca giriş 5V'a gider. Boştaki kondansatörü yalnızca 100k doldurur, bu biraz sürer.
    const bos = this.hal === 'sinyal' || !this.#temasVar;
    let hedef;
    if (bos || this.hal === 'toprak') hedef = KART.besleme;
    else if (this.hal === 'besleme') hedef = sensor.beslemesizGerilim(konum);
    else hedef = sensor.gerilim(konum);

    const sureMs = KART.yukariDirenc * KART.kondansator * 1000;
    if (this.#girisVolt === null || !bos) this.#girisVolt = hedef;
    else this.#girisVolt += (hedef - this.#girisVolt) * (1 - Math.exp(-dtMs / sureMs));

    const ham = voltHam(this.#girisVolt) + Math.round(gurultu() * this.titreme);
    return { volt: this.#girisVolt, ham: Math.max(0, Math.min(HAM_MAX, ham)) };
  }
}
