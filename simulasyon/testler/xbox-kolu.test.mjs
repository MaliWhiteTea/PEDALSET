import assert from 'node:assert/strict';
import test from 'node:test';
import { basilma, kameraHizi, kaynakAdi, Ogrenici, varsayilanAtama } from '../kaynak/xbox-kolu.js';

const kol = (mapping, axes, tuslar = {}) => ({
  mapping, axes, buttons: Array.from({ length: 17 }, (_, i) => ({ value: tuslar[i] ?? 0 })),
});

test('standart kol: RT gaz, LT fren, sol çubuk yukarı debriyaj', () => {
  const k = kol('standard', [0, -1, 0, 0], { 6: 0.25, 7: 0.5 }), a = varsayilanAtama(k);
  assert.equal(basilma(k, a.gaz), 0.5);
  assert.equal(basilma(k, a.fren), 0.25);
  assert.equal(basilma(k, a.debriyaj), 1);
  assert.deepEqual(['gaz', 'fren', 'debriyaj'].map((p) => kaynakAdi(k, a[p])), ['RT', 'LT', 'Sol çubuk yukarı']);
  assert.equal(basilma(kol('standard', [0, -0.05, 0, 0]), a.debriyaj), 0, 'çubuk kayması pedala basmamalı');
  assert.equal(basilma(kol('standard', [0, 1, 0, 0]), a.debriyaj), 0, 'ters yön basmamalı');
});

test('tanınmayan kol: tetikler -1..1 ekseninden okunur', () => {
  const k = kol('', [0, 0, -1, 0, 0, 0]), a = varsayilanAtama(k);
  assert.equal(basilma(k, a.fren), 0);
  assert.equal(basilma(k, a.gaz), 0.5);
});

test('atama öğrenme: tetik, çubuk yönü ve dokunulmamış ham tetik', () => {
  let o = new Ogrenici(kol('standard', [0, 0, 0, 0]));
  assert.equal(o.dene(kol('standard', [0, 0.3, 0, 0], { 5: 0.4 })), null);
  assert.deepEqual(o.dene(kol('standard', [0, 0, 0, 0.9])), { tur: 'axes', no: 3, bos: 0, dolu: 1 });
  assert.equal(o.dene(kol('standard', [0, 0, 0, 0], { 7: 0.9 })).no, 7);
  o = new Ogrenici(kol('', [0, 0, 0, 0, 0, 0]));
  assert.equal(o.dene(kol('', [0, 0, 0, 0, 0, -0.95])), null);
  assert.deepEqual(o.dene(kol('', [0, 0, 0, 0, 0, 0.2])), { tur: 'axes', no: 5, bos: -1, dolu: 1 });
});

test('sağ çubuk kamerayı döndürür, pedala atanınca döndürmez', () => {
  const k = kol('standard', [0, 0, 1, 0]), a = varsayilanAtama(k);
  assert.ok(kameraHizi(k, a)[0] > 2 && kameraHizi(k, a)[1] === 0);
  assert.deepEqual(kameraHizi(kol('standard', [1, 1, 0.08, -0.05]), a), [0, 0]);
  assert.deepEqual(kameraHizi(k, { ...a, debriyaj: { tur: 'axes', no: 3, bos: 0, dolu: 1 } }), [0, 0]);
  const ham = kol('', [0, 0, 1, 0, -1, 0]);
  assert.ok(kameraHizi(ham, varsayilanAtama(ham))[1] < -2);
});
