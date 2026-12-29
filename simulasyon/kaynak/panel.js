// Sağdaki panel: değerleri gösterir, ayarları simülasyona iletir.
import { KABLO_HALLERI } from './kablo.js';
import { SENSORLER } from './sensorler.js';
import { VARSAYIM } from './varsayimlar.js';
import { KABLO_ARIZALI } from './yazilim.js';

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
    for (const [ad, baslik, tus] of SIRA) {
      const d = document.createElement('div');
      d.className = 'pedal';
      d.style.setProperty('--renk', this.renkler[ad]);
      d.innerHTML = `<button class="ad" type="button"><i></i>${baslik} <kbd>${tus}</kbd></button>
        <output></output>
        <div class="cubuk" aria-hidden="true"><b></b></div>
        <input type="range" min="0" max="100" value="0" aria-label="${baslik} pedalına bas">`;
      const s = (this.satir[ad] = {
        kutu: d, dugme: d.querySelector('button'), deger: d.querySelector('output'),
        dolu: d.querySelector('b'), ayak: d.querySelector('input'),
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

    const titreme = () => {
      sim.titremeAyarla(+$('#titreme').value);
      $('#titremeDeger').textContent = `±${$('#titreme').value}`;
    };
    $('#titreme').value = VARSAYIM.titreme.deger;
    $('#titreme').oninput = titreme;
    titreme();

    for (const alan of ['filtre', 'koruma']) {
      $(`#${alan}`).checked = sim[alan];
      $(`#${alan}`).onchange = (e) => { sim[alan] = e.target.checked; sim.kur(); };
    }
  }

  #dugmeler(yakinPlan) {
    this.yakin = false;
    $('#gosteri').onclick = () => (this.ayak.gosteride ? this.ayak.gosteriyiDurdur() : this.ayak.gosteriyiBaslat());
    $('#yakin').onclick = () => {
      this.yakin = !this.yakin;
      $('#yakin').setAttribute('aria-pressed', this.yakin);
      document.body.classList.toggle('yakin', this.yakin);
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
      const li = document.createElement('li');
      li.textContent = `${v.ad}: ${String(v.deger).replace('.', ',')} ${v.birim} (${v.not})`;
      $('#varsayimlar').append(li);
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
      s.dolu.style.width = `${p.oyun / 10.23}%`;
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
    $('#gosteri').setAttribute('aria-pressed', this.ayak.gosteride);
    $('#gosteri').textContent = this.ayak.gosteride ? 'Gösteriyi durdur' : 'Gösteriyi başlat';
    this.#durum();
  }

  #durum() {
    let tur = 'iyi', metin = 'Kablolar sağlam, yazılım bir sorun görmüyor.';
    for (const [ad, baslik] of SIRA) {
      const p = this.sim.pedal[ad];
      if (p.kablo.hal === 'saglam' && p.kabloDurumu !== KABLO_ARIZALI) continue;
      const tehlikeli = p.kablo.hal === 'besleme' && !this.sim.koruma;
      tur = tehlikeli ? 'kotu' : 'uyari';
      metin = tehlikeli
        ? `${baslik} pedalına basılmıyor olsa bile oyun onu tam basılı sanıyor. "Kopuk kablo koruması"nı açıp farkı gör.`
        : p.kablo.hal === 'temassiz' ? `${baslik} kablosu temassız, bastığın pedal bir var bir yok oluyor.`
          : `${baslik} kablosu kopuk. Pedal basılmamış sayılıyor, yani güvenli taraf.`;
      if (tehlikeli) break;
    }
    const d = $('#durum');
    if (d.dataset.metin === metin) return;
    d.dataset.metin = metin;
    d.className = tur;
    d.querySelector('b').textContent = { iyi: '✓', uyari: '!', kotu: '⚠' }[tur];
    d.querySelector('span').textContent = metin;
  }
}
