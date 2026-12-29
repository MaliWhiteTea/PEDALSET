// Pedal kolu, amortisör ve TPU'nun yerlerini açıdan hesaplar.
// Ölçüler model/parcalar.json içinden gelir, 3D modelle aynıdır.
const RAD = Math.PI / 180;

export function dondur([v, u], derece) {
  const t = derece * RAD;
  return [u * Math.sin(t) + v * Math.cos(t), u * Math.cos(t) - v * Math.sin(t)];
}

export class Kinematik {
  constructor(sabit, pedal) {
    this.sabit = sabit;
    this.pedal = pedal;
    this.delik = pedal.delik.at(-1); // Debriyajda üst delik: belirgin hafifleme
    this.yatis = sabit.YATIS[sabit.YAT0];
  }

  // konum 0..1 -> kolun dikeyden açısı
  aci(konum) { return this.sabit.BIRAK + this.pedal.strok * konum; }

  hesapla(konum) {
    const { MIL, BIRAK, ITICI_R, TPU_L, YAY_ON, YAY_ARKA } = this.sabit, c = this.pedal;
    const aci = this.aci(konum), q = dondur(c.P, aci);
    const on = [MIL[0] + q[0], MIL[1] + q[1]];
    const dy = this.delik[0] - on[0], dz = this.delik[1] - on[1], boy = Math.hypot(dy, dz);

    const egim = this.yatis.aci - BIRAK, o = dondur(this.yatis.L, egim);
    const w = dondur([-o[0], 58 - o[1]], aci);

    let tpu = null;
    if (c.tpu) {
      const uc = [-1, 1].map((i) => {
        const n = dondur([c.itV, c.itU + i * ITICI_R], aci);
        return n[0] * c.eksen[0] + n[1] * c.eksen[1];
      });
      const ezilme = Math.max(0, Math.max(...uc) - c.s0);
      tpu = {
        yer: [c.tpu_yer[0] + c.eksen[0] * ezilme, c.tpu_yer[1] + c.eksen[1] * ezilme],
        yon: c.eksen,
        olcek: (TPU_L - ezilme) / TPU_L,
      };
    }
    return {
      aci,
      yuz: { yer: [MIL[0] + w[0], MIL[1] + w[1]], aci: aci + egim },
      amortisor: { on, arka: this.delik, yon: [dy / boy, dz / boy], yayOlcek: (boy - YAY_ON - YAY_ARKA) / c.yl0 },
      tpu,
    };
  }
}
