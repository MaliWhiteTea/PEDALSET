// Pedal değerlerinin oyunda ne yaptığını göstermek için çok basit bir araba. Gerçek araç hesabı değildir.
const EN_COK_HIZ = 220;

export class Araba {
  hiz = 0; // km/h

  adim(dtMs, { gaz, fren, debriyaj }) {
    const t = dtMs / 1000;
    const cekis = 45 * gaz * (1 - debriyaj) * (1 - this.hiz / EN_COK_HIZ);
    const direnc = this.hiz > 0 ? 2 + this.hiz * 0.02 : 0;
    this.hiz = Math.max(0, this.hiz + (cekis - fren * 60 - direnc) * t);
  }
}
