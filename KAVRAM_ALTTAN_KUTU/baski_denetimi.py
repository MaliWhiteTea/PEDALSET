"""Basılacak her parçayı baskı yönünde denetler: tabla teması, desteksiz çıkıntı, en ince duvar, boy.

Çalıştırma:  ~/.local/share/build123d/bin/python baski_denetimi.py
Kural: 45 dereceden yatık çıkıntı yok; yalnız iki yanı dayalı köprü ve yatay delik tavanı olabilir (en çok KOPRU mm).
"""
import math
import sys

import numpy as np

import pedal_seti as p

TABLA, KOPRU, DUVAR = 220.0, 10.0, 1.2
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ters = lambda v: tuple(-q for q in v)
# Parça -> baskıda yukarı bakan yön (parçanın kendi ekseninde)
YON = dict(taban=Z, kulak_sag=X, kulak_sol=ters(X), kol_sag=X, kol_sol=ters(X), aci_blok=X, yuz=ters(Y), itici=ters(Y),
           arka_destek=Z, on_kulak_sag=ters(X), on_kulak_sol=X, tpu_destek=Z, sensor_kapak=ters(X),
           dayama_on=X, dayama_arka=X, ara_arka=X, yatak_sag=X, yatak_sol=X, tpu=Z,
           kutu_govde=Z, kutu_kapak=ters(Z), kutu_panel=X, kanal=Y, kanal_pul=Y, ayak=ters(Z), mandal=ters(Z), durdurucu=ters(Y))


def denetle(s, yon):
    vs, fs = s.tessellate(.05, .2)
    v = np.array([(q.X, q.Y, q.Z) for q in vs])
    u = np.array(yon, float)
    a = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a)
    v = v @ np.array([a, np.cross(u, a), u]).T
    v -= v.min(0)
    t = v[np.array(fs)]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); al = np.linalg.norm(n, axis=1) / 2
    t, n, al = t[al > 1e-7], n[al > 1e-7], al[al > 1e-7]
    n /= 2 * al[:, None]
    yer = t[:, :, 2].max(1) < .02
    temas = al[yer & (n[:, 2] < -.99)].sum()
    # çıkıntılar: komşu üçgenleri birleştir
    kotu = np.where((n[:, 2] < -.72) & ~yer)[0]
    ata = {i: i for i in kotu}
    def kok(i):
        while ata[i] != i:
            i = ata[i]
        return i
    kose = {}
    for i in kotu:
        for q in t[i].round(2):
            k = tuple(q); j = kose.setdefault(k, i); ata[kok(i)] = kok(j)
    grup = {}
    for i in kotu:
        grup.setdefault(kok(i), []).append(i)
    cik = []
    for g in grup.values():
        # köprü açıklığı: çıkıntının içine sığan en büyük dairenin çapı
        ken = {}
        for q in t[g][:, :, :2]:
            for i in range(3):
                a, b = sorted((tuple(q[i].round(2)), tuple(q[(i + 1) % 3].round(2))))
                ken[a, b] = ken.get((a, b), 0) + 1
        ken = np.array([k for k, m in ken.items() if m == 1 and k[0] != k[1]])
        w = np.random.default_rng(0).dirichlet((1, 1, 1), 12)
        q = np.einsum("ki,gij->gkj", w, t[g][:, :, :2]).reshape(-1, 2)[:6000]
        d = np.full(len(q), 1e9)
        for a, b in ken:
            ab = b - a
            d = np.minimum(d, np.linalg.norm(q - a - np.clip((q - a) @ ab / (ab @ ab), 0, 1)[:, None] * ab, axis=1))
        en = 2 * d.max()
        cik.append((round(float(en), 1), round(float(al[g].sum()), 1), tuple((t[g].reshape(-1, 3).mean(0)).round(1).tolist())))
    # duvar: yüz ortalarından içeri ışın
    r = np.random.default_rng(0)
    sec = r.choice(len(t), min(700, len(t)), p=al / al.sum())
    b = r.random((len(sec), 2)); b = np.where(b.sum(1, keepdims=True) > 1, 1 - b, b)
    o = t[sec, 0] + b[:, :1] * (t[sec, 1] - t[sec, 0]) + b[:, 1:] * (t[sec, 2] - t[sec, 0])
    e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    ince = 1e9
    for oo, d in zip(o - n[sec] * .001, -n[sec]):
        h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; f = np.where(ok, 1 / np.where(ok, det, 1), 0)
        w = oo - t[:, 0]; uu = f * (w * h).sum(1); q = np.cross(w, e1); vv = f * (q @ d); k = f * (e2 * q).sum(1)
        m = ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (k > .02) & (n @ d > .7)      # yalnız karşı yüz
        if m.any():
            ince = min(ince, k[m].min())
    return np.ptp(v, axis=0), temas, sorted(cik, reverse=True), ince


def tel_denetle(ped):
    """Sarılı üç teli (paylı) sensörden taban çıkışına geçirir: değdiği parçalar ve tırnakların yanındaki en dar giriş (mm)."""
    r, p.DEMET_R = p.DEMET_R, p.DEMET_R + p.DEMET_PAY
    P = [(q, p.liste(q["s"])) for q in p.parcalar(ped) if q["grup"] == "sabit"]
    p.DEMET_R = r
    kotu = [q for q in p.cakisma(P, True)[1] if "kablo" in q[:2] and q[0] != q[1]]
    t = next(s[0] for q, s in P if q["k"] == "taban")
    ag = 9.0
    for y in range(-41, 60):                 # kanalın ağzında (z 0,6) duvardan duvara boşluk
        k = t & p.kutu(-3, 3, y, y + .1, .55, .65)
        for s in (k.solids() if k else ()):
            b = s.bounding_box()
            ag = min(ag, max(b.min.X + 3, 3 - b.max.X))
    return kotu, ag


if __name__ == "__main__":
    hata = False
    for ped in p.PEDAL:
        kotu, ag = tel_denetle(ped)
        v = bool(kotu) or ag < 2 * p.DEMET_R + .3
        hata |= v
        print(f"{ped:9}kablo yolu    sarılı 3 tel {2 * p.DEMET_R:.1f} mm (denenen {2 * (p.DEMET_R + p.DEMET_PAY):.1f}), tırnak yanı {ag:.1f} mm, {'SORUN ' + str(kotu) if v else 'uygun'}")
    P = [(ped, q) for ped in p.PEDAL for q in p.parcalar(ped)] + [("kutu", q) for q in p.kutu_parcalari()]
    for ped, q in P:
        if q["k"] not in YON or (q["k"].startswith("yatak") and ped == "fren"):
            continue
        for s in p.liste(q["s"])[:1]:
            boy, temas, cik, ince = denetle(s, YON[q["k"]])
            # Gaz yay kulağında pimin dibi tablaya yatan 3 katlık taban; yük taşımaz, yalnız pimi tutar
            sorun = [f"köprü {c}" for c in cik if c[0] > KOPRU] + (["tabla temasi az"] if temas < 20 else []) \
                + (["ince duvar"] if ince < (.6 if ped == "gaz" and q["k"].startswith("on_kulak") else DUVAR) - .02 else []) + (["tablaya sığmıyor"] if max(boy[:2]) > TABLA else [])
            hata |= bool(sorun)
            print(f"{ped:9}{q['k']:13} {boy[0]:.0f}x{boy[1]:.0f}x{boy[2]:.0f} mm, temas {temas:.0f} mm2, en ince {ince:.1f}, "
                  f"köprüler {[c[:2] for c in cik if c[0] > 3][:8]} {'SORUN ' + str(sorun) if sorun else 'uygun'}")
    sys.exit(hata)
