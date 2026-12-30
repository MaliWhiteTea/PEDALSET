// Sensör hesabı + kablo + gerçek pedal yazılımı birlikte denenir:  npm test
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { PEDALLAR, Simulasyon } from '../kaynak/simulasyon.js';
import { yazilimYukle } from '../kaynak/yazilim.js';

const model = JSON.parse(readFileSync(new URL('../model/parcalar.json', import.meta.url)));
const stroklar = Object.fromEntries(PEDALLAR.map((a) => [a, model.pedal[a].strok]));
const wasm = readFileSync(new URL('../yapi/cekirdek.wasm', import.meta.url));

async function yeni(sensor, ayarla = {}) {
  const s = new Simulasyon(await yazilimYukle(wasm), stroklar);
  Object.assign(s, { sensorAdi: sensor }, ayarla);
  s.kur();
  return s;
}
const bas = (s, ad, konum) => { s.pedal[ad].hedef = s.pedal[ad].konum = konum; };
const yurut = (s, n) => { for (let i = 0; i < n; i++) s.adim(); };

test('hall: düzeltme açıkken oyun değeri pedalı izler', async (t) => {
  const enBuyuk = {};
  for (const duzeltme of [false, true]) {
    const s = await yeni('hall', { duzeltme });
    s.titremeAyarla(0);
    for (const ad of ['gaz', 'debriyaj']) {
      const satir = [];
      let hata = 0;
      for (let k = 0; k <= 20; k++) {
        bas(s, ad, k / 20);
        yurut(s, 60);
        const oyun = s.pedal[ad].oyun / 10.23;
        if (k >= 4 && k <= 16) hata = Math.max(hata, Math.abs(oyun - k * 5));
        if (k <= 10) satir.push(`${k * 5}>${Math.round(oyun)}`);
      }
      (enBuyuk[ad] ??= {})[duzeltme] = hata;
      t.diagnostic(`${ad} düzeltme ${duzeltme ? 'açık' : 'kapalı'}, pedal%>oyun%: ${satir.join(' ')}  %20-80 arası en büyük fark ${hata.toFixed(1)}`);
    }
  }
  for (const h of Object.values(enBuyuk)) assert.ok(h.true < 3 && h.true < h.false / 2);
});

for (const sensor of ['hall', 'pot']) {
  test(`${sensor}: bırakılmış 0, basılı 1023, basınca ham değer düşer, oyun değeri artar`, async (t) => {
    const s = await yeni(sensor);
    for (const ad of PEDALLAR) {
      let once = -1, hamOnce = 1024;
      const satir = [];
      for (let k = 0; k <= 20; k++) {
        bas(s, ad, k / 20);
        yurut(s, 60);
        const p = s.pedal[ad];
        assert.ok(p.oyun >= once && p.ham <= hamOnce, `${ad} %${k * 5}`);
        if (k === 0) assert.equal(p.oyun, 0);
        once = p.oyun; hamOnce = p.ham;
        if (k % 2 === 0) satir.push(`${p.ham}>${Math.round(p.oyun / 10.23)}`);
      }
      assert.equal(once, 1023);
      t.diagnostic(`${ad} ham>oyun%: ${satir.join('  ')}`);
    }
  });

  test(`${sensor}: 5V kopunca koruma kapalıyken tam basılı, açıkken 0`, async () => {
    for (const koruma of [false, true]) {
      const s = await yeni(sensor, { koruma });
      for (const ad of PEDALLAR) for (const konum of [0, 0.5, 1]) {
        bas(s, ad, konum);
        s.pedal[ad].kablo.hal = 'besleme';
        yurut(s, 60);
        assert.equal(s.pedal[ad].oyun, koruma ? 0 : 1023, `${ad} ${konum}`);
        assert.equal(s.pedal[ad].kabloDurumu, 2);
      }
    }
  });

  test(`${sensor}: sinyal ya da GND kopunca pedal bırakılmış okunur`, async () => {
    for (const koruma of [false, true]) for (const hal of ['sinyal', 'toprak']) {
      const s = await yeni(sensor, { koruma });
      bas(s, 'fren', 1);
      yurut(s, 60);
      assert.equal(s.pedal.fren.oyun, 1023);
      s.pedal.fren.kablo.hal = hal;
      yurut(s, 60);
      assert.equal(s.pedal.fren.oyun, 0);
      s.pedal.fren.kablo.hal = 'saglam';
      yurut(s, 60);
      assert.equal(s.pedal.fren.oyun, 1023, 'düzelince geri gelmeli');
    }
  });

  test(`${sensor}: en yüksek titremede sağlam kablo arıza sayılmaz, filtre titremeyi azaltır`, async (t) => {
    const oynama = {};
    for (const filtre of [false, true]) {
      const s = await yeni(sensor, { filtre, koruma: true });
      s.titremeAyarla(20);
      for (const konum of [0, 0.5, 1]) {
        for (const ad of PEDALLAR) bas(s, ad, konum);
        const g = [];
        for (let i = 0; i < 2000; i++) {
          s.adim();
          for (const ad of PEDALLAR) assert.equal(s.pedal[ad].kabloDurumu, 0);
          if (i > 200) g.push(s.pedal.gaz.oyun);
        }
        if (konum === 0.5) {
          const o = g.reduce((a, b) => a + b) / g.length;
          oynama[filtre] = Math.sqrt(g.reduce((a, b) => a + (b - o) ** 2, 0) / g.length);
        }
      }
    }
    t.diagnostic(`gaz yarı basılı, standart sapma: filtresiz ${oynama.false.toFixed(1)}, filtreli ${oynama.true.toFixed(1)}`);
    assert.ok(oynama.true < oynama.false * 0.6);
  });
}
