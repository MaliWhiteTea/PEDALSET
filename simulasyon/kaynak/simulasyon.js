// Bütün zinciri yürütür:  ayak -> pedal -> sensör -> kablo -> yazılım -> oyun
// Ekranla ilgisi yoktur, testlerde de tarayıcıda da aynı çalışır.
import { Kablo } from './kablo.js';
import { SENSORLER } from './sensorler.js';

export const PEDALLAR = ['gaz', 'fren', 'debriyaj']; // Sıra C++'taki PedalNo ile aynı
// Pedalın ayağı izleme süresi. Tuş ve fare aç/kapa olduğu için yumuşatılır, sürekli giriş neredeyse aynen geçer.
const AYAK_SURESI_MS = 70;
const DOGRUDAN_SURE_MS = 8;

export class Simulasyon {
  sensorAdi = 'hall';
  duzeltme = true; // Kapalıyken yazılım sensörün yalnızca iki ucunu bilir

  // stroklar: { gaz: derece, ... }
  constructor(yazilim, stroklar) {
    this.yazilim = yazilim;
    this.pedal = {};
    PEDALLAR.forEach((ad, no) => {
      this.pedal[ad] = {
        ad, no, strok: stroklar[ad],
        hedef: 0, konum: 0, dogrudan: false, kablo: new Kablo(),
        volt: 0, ham: 0, suzulmus: 0, oyun: 0, kabloDurumu: 0,
      };
    });
    const { yumusatma, koruma } = yazilim.ayar(0);
    this.filtre = yumusatma > 0;
    this.koruma = koruma;
    this.kur();
  }

  // Sensör ya da yazılım ayarı değişince çağrılır
  kur() {
    for (const p of Object.values(this.pedal)) {
      const ayar = this.yazilim.ayar(p.no);
      p.sensor = SENSORLER[this.sensorAdi].olustur({ strok: p.strok, potUclar: ayar.uclar });
      this.yazilim.kur(p.no, {
        olcumler: this.duzeltme ? p.sensor.olcumler : p.sensor.uclar,
        yumusatma: this.filtre ? ayar.yumusatma : 0,
        koruma: this.koruma,
      });
    }
  }

  titremeAyarla(deger) {
    for (const p of Object.values(this.pedal)) p.kablo.titreme = deger;
  }

  // Leonardo'nun bir okuma turu
  adim() {
    const dt = this.yazilim.okumaAraligiMs;
    for (const p of Object.values(this.pedal)) {
      p.konum += (p.hedef - p.konum) * (1 - Math.exp(-dt / (p.dogrudan ? DOGRUDAN_SURE_MS : AYAK_SURESI_MS)));
      Object.assign(p, p.kablo.oku(p.sensor, p.konum, dt));
      const s = this.yazilim.isle(p.no, p.ham);
      p.oyun = s.oyun;
      p.suzulmus = s.suzulmus;
      p.kabloDurumu = s.kablo;
    }
  }
}
