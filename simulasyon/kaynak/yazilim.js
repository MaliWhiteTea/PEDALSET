// Leonardo'daki pedal yazılımının WebAssembly hâli. Hesap C++ tarafındadır (src/cekirdek).
export async function yazilimYukle(baytlar) {
  const { instance } = await WebAssembly.instantiate(baytlar);
  const c = instance.exports;
  c._initialize?.();
  return {
    okumaAraligiMs: c.okumaAraligiMs(),
    ayar: (p) => ({
      uclar: [c.ayarHamBirakilmis(p), c.ayarHamBasili(p)],
      yumusatma: c.ayarYumusatma(p),
      koruma: !!c.ayarKoruma(p),
    }),
    kur(p, { olcumler, yumusatma, koruma }) {
      olcumler.forEach((ham, i) => c.olcumYaz(i, ham));
      c.kur(p, olcumler.length, yumusatma, koruma ? 1 : 0);
    },
    isle(p, ham) {
      const oyun = c.isle(p, ham);
      return { oyun, suzulmus: c.suzulmus(p), kablo: c.kabloDurumu(p) };
    },
  };
}
