// Son saniyelerin kayan grafiği: sensörün işlenmemiş değeri ve oyuna giden değer (ikisi de %).
const SURE_S = 8;
const KENAR = { sol: 34, sag: 10, ust: 8, alt: 18 };

export class Grafik {
  #olcum = [];

  constructor(tuval, ipucu) {
    this.tuval = tuval;
    this.ipucu = ipucu;
    this.fareX = null;
    tuval.addEventListener('pointermove', (e) => { this.fareX = e.offsetX; });
    tuval.addEventListener('pointerleave', () => { this.fareX = null; });
  }

  temizle() { this.#olcum = []; }

  ekle(saniye, ham, oyun) {
    this.#olcum.push({ s: saniye, ham, oyun });
    while (this.#olcum[0].s < saniye - SURE_S) this.#olcum.shift();
  }

  ciz(renk) {
    const oran = Math.min(devicePixelRatio, 2), G = this.tuval.clientWidth, Y = this.tuval.clientHeight;
    if (this.tuval.width !== G * oran || this.tuval.height !== Y * oran) {
      this.tuval.width = G * oran;
      this.tuval.height = Y * oran;
    }
    const c = this.tuval.getContext('2d'), son = this.#olcum.at(-1)?.s ?? 0;
    const X = (s) => G - KENAR.sag - ((son - s) / SURE_S) * (G - KENAR.sol - KENAR.sag);
    const D = (v) => Y - KENAR.alt - (v / 100) * (Y - KENAR.ust - KENAR.alt);
    c.setTransform(oran, 0, 0, oran, 0, 0);
    c.clearRect(0, 0, G, Y);

    c.font = '11px system-ui, sans-serif';
    c.fillStyle = '#93a0ae';
    c.strokeStyle = '#29323d';
    c.lineWidth = 1;
    c.textAlign = 'right';
    c.textBaseline = 'middle';
    for (const v of [0, 50, 100]) {
      c.beginPath(); c.moveTo(KENAR.sol, D(v)); c.lineTo(G - KENAR.sag, D(v)); c.stroke();
      c.fillText(`%${v}`, KENAR.sol - 6, D(v));
    }
    c.textBaseline = 'alphabetic';
    c.fillText('şimdi', G - KENAR.sag, Y - 3);
    c.textAlign = 'left';
    c.fillText(`${SURE_S} sn önce`, KENAR.sol, Y - 3);

    const cizgi = (alan, r, kalin) => {
      c.beginPath();
      this.#olcum.forEach((o, i) => (i ? c.lineTo(X(o.s), D(o[alan])) : c.moveTo(X(o.s), D(o[alan]))));
      Object.assign(c, { strokeStyle: r, lineWidth: kalin, lineJoin: 'round' });
      c.stroke();
    };
    cizgi('ham', '#8a96a3', 1.25);
    cizgi('oyun', renk, 2);
    this.#ipucuCiz(c, X, D, renk, Y);
  }

  #ipucuCiz(c, X, D, renk, Y) {
    const yakin = this.fareX === null ? null : this.#olcum.reduce(
      (a, o) => (!a || Math.abs(X(o.s) - this.fareX) < Math.abs(X(a.s) - this.fareX) ? o : a), null);
    this.ipucu.hidden = !yakin;
    if (!yakin) return;
    const x = X(yakin.s);
    c.strokeStyle = '#5b6875';
    c.lineWidth = 1;
    c.beginPath(); c.moveTo(x, KENAR.ust); c.lineTo(x, Y - KENAR.alt); c.stroke();
    c.fillStyle = renk;
    c.beginPath(); c.arc(x, D(yakin.oyun), 4, 0, 7); c.fill();
    this.ipucu.textContent = `Oyun %${yakin.oyun.toFixed(0)} · yazılımsız %${yakin.ham.toFixed(0)}`;
    this.ipucu.style.left = `${Math.min(Math.max(x, 90), this.tuval.clientWidth - 90)}px`;
  }
}
