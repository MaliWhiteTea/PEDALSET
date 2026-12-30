// Sağdaki panel: değerleri gösterir, ayarları simülasyona iletir.
import { KABLO_HALLERI } from './kablo.js';
import { SENSORLER } from './sensorler.js';
import { VARSAYIM } from './varsayimlar.js';

const $ = (secici) => document.querySelector(secici);
const sayi = (x, hane = 0) => x.toFixed(hane).replace('.', ',');
const yuzde = (x) => Math.round(x / 10.23);
// Ekranda soldan sağa, gerçek pedal sırası
export const SIRA = [['debriyaj', 'Debriyaj', 'A'], ['fren', 'Fren', 'S'], ['gaz', 'Gaz', 'D']];
const AD = Object.fromEntries(SIRA);

export class Panel {
  secili = 'fren';

  constructor(sim, ayak, renkler, { secildi, yakinPlan }) {
    this.sim = sim;
    this.ayak = ayak;
    this.renkler = renkler;
    this.secildi = secildi;
    this.#pedallar();
    this.#ayarlar();
    this.#dugmeler(yakinPlan);
    this.#varsayimlar();
    this.sec(this.secili);
  }

  #pedallar() {
    this.satir = {};
    for (const [ad, baslik] of SIRA) {
      const d = document.createElement('div');
      d.className = 'pedal';
      d.style.setProperty('--renk', this.renkler[ad]);
      d.innerHTML = `<button class="ad" type="button"><i></i>${baslik}</button>
        <output></output>
        <input type="range" min="0" max="100" value="0" aria-label="${baslik} pedalına bas">`;
      const s = (this.satir[ad] = {
        kutu: d, dugme: d.querySelector('button'), deger: d.querySelector('output'),
        ayak: d.querySelector('input'),
      });
      s.dugme.onclick = () => this.sec(ad);
      s.ayak.oninput = () => { this.sec(ad); this.ayak.ayarla(ad, s.ayak.value / 100); };
      $('#pedallar').append(d);
    }
  }

  #ayarlar() {
    const { sim } = this;
    for (const [k, s] of Object.entries(SENSORLER)) $('#sensor').add(new Option(s.ad, k));
    $('#sensor').value = sim.sensorAdi;
    $('#sensor').onchange = (e) => { sim.sensorAdi = e.target.value; sim.kur(); };

    for (const [k, ad] of Object.entries(KABLO_HALLERI)) $('#kablo').add(new Option(ad, k));
    $('#kablo').onchange = (e) => { sim.pedal[this.secili].kablo.hal = e.target.value; };

    const titreme = () => sim.titremeAyarla(+$('#titreme').value);
    $('#titreme').value = VARSAYIM.titreme.deger;
    $('#titreme').oninput = titreme;
    titreme();

    for (const alan of ['duzeltme', 'filtre', 'koruma']) {
      $(`#${alan}`).checked = sim[alan];
      $(`#${alan}`).onchange = (e) => { sim[alan] = e.target.checked; sim.kur(); };
    }
  }

  #dugmeler(yakinPlan) {
    this.yakin = false;
    $('#gosteri').onclick = () => (this.ayak.gosteride ? this.ayak.gosteriyiDurdur() : this.ayak.gosteriyiBaslat());
    $('#yakin').onclick = () => {
      this.yakin = !this.yakin;
      $('#yakin').textContent = this.yakin ? 'Uzaklaş' : 'Sensöre yaklaş';
      yakinPlan(this.yakin ? this.secili : null);
    };
    this.yakinPlan = yakinPlan;
    $('#onar').onclick = () => {
      for (const p of Object.values(this.sim.pedal)) p.kablo.hal = 'saglam';
      $('#kablo').value = 'saglam';
    };
  }

  #varsayimlar() {
    for (const v of Object.values(VARSAYIM)) {
      const dt = document.createElement('dt'), dd = document.createElement('dd');
      dt.textContent = v.ad;
      dd.textContent = `${String(v.deger).replace('.', ',')} ${v.birim}`;
      $('#varsayimlar').append(dt, dd);
    }
  }

  sec(ad) {
    const degisti = ad !== this.secili;
    this.secili = ad;
    for (const a in this.satir) this.satir[a].dugme.setAttribute('aria-pressed', a === ad);
    for (const e of document.querySelectorAll('.secili-ad')) e.textContent = AD[ad];
    $('#panel').style.setProperty('--secili', this.renkler[ad]);
    $('#kablo').value = this.sim.pedal[ad].kablo.hal;
    if (degisti) {
      if (this.yakin) this.yakinPlan(ad);
      this.secildi(ad);
    }
  }

  guncelle(hiz) {
    for (const [ad, s] of Object.entries(this.satir)) {
      const p = this.sim.pedal[ad];
      s.deger.textContent = `%${yuzde(p.oyun)}`;
      s.ayak.value = p.hedef * 100;
      s.kutu.classList.toggle('arizali', p.kablo.hal !== 'saglam');
    }
    const p = this.sim.pedal[this.secili];
    $('#z-aci').textContent = `${sayi(p.konum * p.strok, 1)}°`;
    $('#z-volt').textContent = `${sayi(p.volt, 2)} V`;
    $('#z-ham').textContent = p.ham;
    $('#z-suzulmus').textContent = p.suzulmus;
    $('#z-oyun').textContent = p.oyun;
    $('#hiz').textContent = Math.round(hiz);
    $('#gosteri').textContent = this.ayak.gosteride ? 'Durdur' : 'Oynat';
    this.#durum();
  }

  // Yalnızca sorun varken görünür
  #durum() {
    let metin = '', tehlikeli = false;
    for (const [ad, baslik] of SIRA) {
      const { hal } = this.sim.pedal[ad].kablo;
      if (hal === 'saglam' || tehlikeli) continue;
      tehlikeli = hal === 'besleme' && !this.sim.koruma;
      metin = `${baslik} kablosu ${hal === 'temassiz' ? 'temassız' : 'kopuk'}${tehlikeli ? ', oyun tam basılı sanıyor' : ''}`;
    }
    const d = $('#durum'), yazi = d.querySelector('span');
    d.hidden = !metin;
    d.classList.toggle('kotu', tehlikeli);
    if (yazi.textContent !== metin) yazi.textContent = metin;
  }
}
