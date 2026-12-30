// Giriş noktası: parçaları kurar ve her karede sırayla çalıştırır.
import wasm from '../yapi/cekirdek.wasm';
import model from '../model/parcalar.json';
import { Araba } from './araba.js';
import { Ayak } from './ayak.js';
import { Grafik } from './grafik.js';
import { Panel, SIRA } from './panel.js';
import { Sahne3B } from './sahne3b.js';
import { PEDALLAR, Simulasyon } from './simulasyon.js';
import { yazilimYukle } from './yazilim.js';
import { XboxKolu } from './xbox-kolu.js';

const RENKLER = { gaz: '#00a888', fren: '#e76624', debriyaj: '#338ced' };
const EN_UZUN_KARE_MS = 100; // Sekme arkada kaldıysa geçen süreyi yakalamaya çalışma

const yazilim = await yazilimYukle(wasm);
const stroklar = Object.fromEntries(PEDALLAR.map((ad) => [ad, model.pedal[ad].strok]));
const sim = new Simulasyon(yazilim, stroklar);
const ayak = new Ayak(sim);
const araba = new Araba();
const grafik = new Grafik(document.querySelector('#grafik'), document.querySelector('#ipucu'));

const sahne = new Sahne3B(document.querySelector('#sahne'), model, RENKLER, {
  bas: (ad) => { panel.sec(ad); ayak.bas(ad); },
  birak: (ad) => ayak.birak(ad),
});
const panel = new Panel(sim, ayak, RENKLER, {
  secildi: () => grafik.temizle(),
  yakinPlan: (ad) => sahne.gorunum(ad ?? 'genel'),
});

// Seçili pedal boştaysa kolla basılan pedala geç
const xboxKolu = new XboxKolu(ayak, SIRA, {
  basildi: (ad) => { if (!sim.pedal[panel.secili].hedef) panel.sec(ad); },
  kameraDondur: (yatay, dikey) => sahne.dondur(yatay, dikey),
});

const etiketler = Object.fromEntries(SIRA.map(([ad, baslik, tus]) => {
  const e = document.createElement('div');
  e.className = 'etiket';
  e.style.setProperty('--renk', RENKLER[ad]);
  e.innerHTML = `${baslik}<kbd>${tus}</kbd>`;
  document.querySelector('#sahne').append(e);
  return [ad, e];
}));

// Sensör değerinin hiç işlenmeden oyuna gitmiş hâli, grafikte karşılaştırmak için
function islenmemis({ ham, sensor: { uclar: [a, b] } }) {
  return Math.max(0, Math.min(100, ((ham - a) / (b - a)) * 100));
}

function adim(dt) {
  sim.adim();
  const oran = Object.fromEntries(PEDALLAR.map((ad) => [ad, sim.pedal[ad].oyun / 1023]));
  araba.adim(dt, oran);
  sure += dt / 1000;
  const p = sim.pedal[panel.secili];
  grafik.ekle(sure, islenmemis(p), p.oyun / 10.23);
}

let sure = 0, birikmis = 0, onceki = performance.now();
function kare(simdi) {
  ayak.guncelle(simdi);
  xboxKolu.guncelle(simdi);
  birikmis += Math.min(EN_UZUN_KARE_MS, simdi - onceki);
  onceki = simdi;
  for (const dt = yazilim.okumaAraligiMs; birikmis >= dt; birikmis -= dt) adim(dt);

  for (const ad of PEDALLAR) {
    const p = sim.pedal[ad];
    sahne.pedalGuncelle(ad, p.konum, p.kablo.hal !== 'saglam');
  }
  sahne.ciz();
  for (const ad of PEDALLAR) {
    const yer = sahne.etiketYeri(ad);
    etiketler[ad].hidden = !yer;
    if (yer) etiketler[ad].style.transform = `translate(${yer[0]}px, ${yer[1]}px) translate(-50%, -100%)`;
  }
  panel.guncelle(araba.hiz);
  grafik.ciz(RENKLER[panel.secili]);
  requestAnimationFrame(kare);
}
requestAnimationFrame(kare);
document.body.classList.add('hazir');
