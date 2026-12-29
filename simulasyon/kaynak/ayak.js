// Pedallara kimin bastığını yönetir: klavye, 3D modele tıklama, çubuklar ya da gösteri.
import { PEDALLAR } from './simulasyon.js';

const TUSLAR = { KeyA: 'debriyaj', KeyS: 'fren', KeyD: 'gaz' };

// Gösteri: [saniye, debriyaj, fren, gaz]
const GOSTERI = [
  [0, 0, 0, 0], [0.7, 1, 0, 0], [1.6, 1, 0, 0.35], [2.6, 0, 0, 0.6], [4.4, 0, 0, 1],
  [5, 1, 0, 0.1], [5.7, 0, 0, 0.8], [7.6, 0, 0, 1], [8.1, 0, 0, 0], [8.7, 0, 0.55, 0],
  [10, 0.2, 1, 0], [11.2, 1, 0.5, 0], [12, 0, 0, 0], [13, 0, 0, 0],
];

export class Ayak {
  #gosteriBasi = null;

  constructor(simulasyon) {
    this.sim = simulasyon;
    addEventListener('keydown', (e) => {
      // Ctrl+S gibi kısayollara ve açılır listelere karışma
      if (e.repeat || e.ctrlKey || e.metaKey || e.altKey || e.target.tagName === 'SELECT') return;
      if (TUSLAR[e.code]) this.bas(TUSLAR[e.code]);
    });
    addEventListener('keyup', (e) => { if (TUSLAR[e.code]) this.birak(TUSLAR[e.code]); });
    addEventListener('blur', () => { if (!this.gosteride) PEDALLAR.forEach((a) => this.birak(a)); });
  }

  get gosteride() { return this.#gosteriBasi !== null; }

  // dogrudan: giriş zaten sürekliyse (kol tetiği) hareket ayrıca yumuşatılmaz
  ayarla(ad, konum, dogrudan = false) {
    this.gosteriyiDurdur();
    Object.assign(this.sim.pedal[ad], { hedef: konum, dogrudan });
  }
  bas(ad) { this.ayarla(ad, 1); }
  birak(ad) { if (!this.gosteride) this.sim.pedal[ad].hedef = 0; }

  gosteriyiBaslat() { this.#gosteriBasi = performance.now(); }
  gosteriyiDurdur() {
    if (!this.gosteride) return;
    this.#gosteriBasi = null;
    PEDALLAR.forEach((a) => { this.sim.pedal[a].hedef = 0; });
  }

  guncelle(simdi) {
    if (!this.gosteride) return;
    const t = (Math.max(0, simdi - this.#gosteriBasi) / 1000) % GOSTERI.at(-1)[0];
    const i = GOSTERI.findIndex((g) => g[0] > t), a = GOSTERI[i - 1], b = GOSTERI[i];
    const k = (t - a[0]) / (b[0] - a[0]);
    ['debriyaj', 'fren', 'gaz'].forEach((ad, n) => { this.sim.pedal[ad].hedef = a[n + 1] + (b[n + 1] - a[n + 1]) * k; });
  }
}
