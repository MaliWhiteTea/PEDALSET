// GEÇİCİ DENEME GİRİŞİ: Xbox kolunun tetik ve çubuklarını ayak yerine kullanır.
// Kol yalnızca pedala ne kadar basıldığını verir; sensör, kablo ve yazılım hesabı aynen çalışır.
//
// Kaldırmak için: bu dosyayı, testler/xbox-kolu.test.mjs'yi ve ana.js'de adı geçen üç satırı sil.
const CUBUK_BOSLUGU = 0.08; // Çubuklar ortada tam 0 durmaz
const OGRENME_ESIGI = 0.6;

// Kaynak: { tur: 'axes' | 'buttons', no, bos: boştaki değer, dolu: tam basılı değer }
const tetik = (no) => ({ tur: 'buttons', no, bos: 0, dolu: 1 });
const eksen = (no, bos, dolu) => ({ tur: 'axes', no, bos, dolu });

const STANDART = { gaz: tetik(7), fren: tetik(6), debriyaj: eksen(1, 0, -1) };
// Tarayıcı kolu tanıyamazsa: Linux'ta Xbox kolunun ham sırası, tetikler -1'den 1'e gider
const HAM_LINUX = { gaz: eksen(5, -1, 1), fren: eksen(2, -1, 1), debriyaj: eksen(1, 0, -1) };

export const varsayilanAtama = (kol) => ({ ...(kol.mapping === 'standard' ? STANDART : HAM_LINUX) });

const oku = (kol, { tur, no }) => (tur === 'buttons' ? kol.buttons[no]?.value : kol.axes[no]) ?? 0;

// 0 = bırakılmış, 1 = tam basılı
export function basilma(kol, kaynak) {
  const ham = (oku(kol, kaynak) - kaynak.bos) / (kaynak.dolu - kaynak.bos);
  const bosluk = kaynak.tur === 'axes' && kaynak.bos === 0 ? CUBUK_BOSLUGU : 0;
  return Math.max(0, Math.min(1, (ham - bosluk) / (1 - bosluk)));
}

const TUS_ADI = ['A', 'B', 'X', 'Y', 'LB', 'RB', 'LT', 'RT', 'Görünüm', 'Menü', 'Sol çubuğa basma', 'Sağ çubuğa basma', 'Yukarı', 'Aşağı', 'Sol', 'Sağ', 'Xbox'];
const EKSEN_ADI = [['Sol çubuk sola', 'Sol çubuk sağa'], ['Sol çubuk yukarı', 'Sol çubuk aşağı'], ['Sağ çubuk sola', 'Sağ çubuk sağa'], ['Sağ çubuk yukarı', 'Sağ çubuk aşağı']];
const HAM_TETIK = { 2: 'LT', 5: 'RT' };

export function kaynakAdi(kol, { tur, no, bos, dolu }) {
  const standart = kol.mapping === 'standard';
  if (tur === 'buttons') return (standart && TUS_ADI[no]) || `Tuş ${no + 1}`;
  if (bos !== 0) return (!standart && HAM_TETIK[no]) || `Eksen ${no + 1}`;
  return ((standart || no < 2) && EKSEN_ADI[no]?.[dolu > 0 ? 1 : 0]) || `Eksen ${no + 1}`;
}

// Kullanıcı bir tetiği ya da çubuğu oynatana kadar bekler, sonra onun kaynağını verir.
export class Ogrenici {
  constructor(kol) {
    this.tus = kol.buttons.map((b) => b.value);
    this.eksen = [...kol.axes];
  }

  dene(kol) {
    const t = kol.buttons.findIndex((b, i) => b.value - (this.tus[i] ?? 0) > OGRENME_ESIGI);
    if (t >= 0) return tetik(t);
    for (const [i, v] of kol.axes.entries()) {
      const ilk = this.eksen[i] ?? 0;
      // Dokunulmamış ham tetik 0 görünür, ilk dokunuşta gerçek yerine (-1 civarı) sıçrar
      if (kol.mapping !== 'standard' && ilk === 0 && v < -0.85) { this.eksen[i] = -1; continue; }
      if (Math.abs(v - ilk) <= OGRENME_ESIGI) continue;
      return ilk < -0.5 ? eksen(i, -1, 1) : eksen(i, 0, Math.sign(v - ilk));
    }
    return null;
  }
}

export class XboxKolu {
  #atama = null;
  #kolId = null;
  #ogrenilen = null; // { ad, ogrenici }
  #ilkEksen = [];
  #oynadi = new Set();
  #basili = {};

  // pedallar: [[ad, başlık], ...]
  constructor(ayak, pedallar, { basildi }) {
    this.ayak = ayak;
    this.basildi = basildi;
    this.#panel(pedallar);
  }

  #panel(pedallar) {
    const b = (this.bolum = document.createElement('section'));
    b.innerHTML = `<h2>Xbox kolu</h2><p class="kol-durum"></p><div class="kol-atama" hidden></div>
      <style>.kol-durum{font-size:13px;color:var(--soluk)}.kol-atama{margin-top:8px}
      .kol-atama div{display:flex;align-items:center;gap:10px;margin-top:6px}
      .kol-atama span{width:72px}.kol-atama b{flex:1;font-weight:500}</style>`;
    document.querySelector('#panel details').before(b);
    this.durum = b.querySelector('.kol-durum');
    this.liste = b.querySelector('.kol-atama');
    this.satir = {};
    for (const [ad, baslik] of pedallar) {
      const d = document.createElement('div');
      d.innerHTML = `<span>${baslik}</span><b></b><button type="button" aria-label="${baslik} için tuşu değiştir">Değiştir</button>`;
      d.querySelector('button').onclick = () => this.#ogrenmeyeBasla(ad);
      this.satir[ad] = d.querySelector('b');
      this.liste.append(d);
    }
  }

  #bul() {
    const kollar = [...(navigator.getGamepads?.() ?? [])].filter((k) => k?.connected);
    return kollar.find((k) => k.id === this.#kolId) ?? kollar[0] ?? null;
  }

  #ogrenmeyeBasla(ad) {
    const kol = this.#bul();
    if (!kol) return;
    this.#ogrenilen = this.#ogrenilen?.ad === ad ? null : { ad, ogrenici: new Ogrenici(kol) };
  }

  // Dokunulmamış ham tetik yarı basılı görünmesin
  #hazirMi(kol, { tur, no, bos }) {
    if (tur === 'buttons' || bos === 0) return true;
    if (kol.axes[no] !== this.#ilkEksen[no]) this.#oynadi.add(no);
    return this.#oynadi.has(no);
  }

  // Her karede bir çağrılır
  guncelle() {
    const kol = this.#bul();
    if (kol && kol.id !== this.#kolId) {
      this.#kolId = kol.id;
      this.#atama = varsayilanAtama(kol);
      this.#ilkEksen = [...kol.axes];
      this.#oynadi.clear();
    }
    if (!kol) this.#ogrenilen = null;
    else if (this.#ogrenilen) {
      const { ad, ogrenici } = this.#ogrenilen, kaynak = ogrenici.dene(kol);
      if (kaynak) {
        this.#atama[ad] = kaynak;
        if (kaynak.tur === 'axes') this.#oynadi.add(kaynak.no);
        this.#ogrenilen = null;
      }
    }

    for (const ad in this.satir) {
      const k = kol && !this.#ogrenilen && this.#atama[ad];
      const v = k && this.#hazirMi(kol, k) ? basilma(kol, k) : 0;
      // Kol boştayken karışma ki fare ve klavye çalışsın
      if (v > 0) {
        if (!this.#basili[ad]) this.basildi(ad);
        this.ayak.ayarla(ad, v, true);
      } else if (this.#basili[ad]) this.ayak.birak(ad);
      this.#basili[ad] = v > 0;
    }
    this.#goster(kol);
  }

  #goster(kol) {
    const yaz = (e, m) => { if (e.textContent !== m) e.textContent = m; };
    this.liste.hidden = !kol;
    yaz(this.durum, kol
      ? 'Kol bağlı. Tetiğe ne kadar basarsan pedal o kadar iner.'
      : 'Kolu bilgisayara bağla, sonra herhangi bir tuşuna bas. Sayfa kolu ancak o zaman görür.');
    if (!kol) return;
    for (const [ad, e] of Object.entries(this.satir)) {
      yaz(e, this.#ogrenilen?.ad === ad ? 'Şimdi tetiği ya da çubuğu oynat' : kaynakAdi(kol, this.#atama[ad]));
    }
  }
}
