"""Debriyaj + fren + gaz KAVRAM modeli (build123d). Baskıya hazır tasarım değildir.

Çalıştırma:  ~/.local/share/build123d/bin/python pedal_seti.py
Üretir: pedal_seti.step/.stl (bırakılmış) ve parcalar.json (goruntuleyici_yap.py kullanır).

Eksenler (mm): x = sağa, y = sürücüden uzağa, z = yukarı. Pedal ölçüleri kendi ortasına göre.
Kol yerel ekseni: v = arkaya (sürücüden uzağa), u = kol boyunca yukarı, başlangıç milde.
"""
import hashlib
import itertools
import json
import math
import os
import sys

from build123d import *

BURASI = os.path.dirname(os.path.abspath(__file__))
rad = math.radians

# --- ortak ölçüler ---------------------------------------------------------
BIRAK = -5.0                       # bırakılmış kol açısı (dikeyden)
MIL = (-61.5, 20.0)                # dönme mili (y, z)
ARKA0 = (63.1, 20.0)               # arka pimin temel yeri (y, z)
TABAN_K = 8.0
KOL_IC, KOL_DIS = 8.5, 16.5
KULAK_IC, KULAK_DIS = 17.0, 25.0
MIK_R, MIK_D, MIK_H, SENSOR_BOSLUK = 28.0, 6.0, 3.0, 3.0
GOVDE_UC = 24.0                    # yay başındaki vidalı gövdenin ucu (ön pimden)
SOMUN0, SOMUN_K = 11.0, 5.0        # ön gerilim somununun başlangıcı ve kalınlığı
AYAR0, AYAR_MAX = 2.0, 6.0         # somunun olağan / en çok kaydırması
PUL_K = 4.0                        # arka yay oturağının kalınlığı
TPU_L, TPU_R, HUCRE_L = 22.0, 11.5, 10.0        # frende TPU boyu ve yük hücresine ayrılan boşluk


def debriyaj_delikleri():
    """Arka destekteki delikler: hepsi bırakılmış konumda yayı aynı boyda tutar."""
    p = on_pim(PEDAL["debriyaj"], BIRAK)
    L = math.hypot(ARKA0[0] - p[0], ARKA0[1] - p[1])
    return [(p[0] + math.sqrt(L * L - (ARKA0[1] + h - p[1]) ** 2), ARKA0[1] + h) for h in (0, 32, 48)]


# P: yay piminin kol üstündeki (v, u) yeri. k, onyuk, tpu: TEMSİLİ sertlikler (N/mm) ve ön sıkışma (mm)
PEDAL = {
    "debriyaj": dict(ad="Debriyaj", x=-100, strok=22, P=(55 * math.cos(rad(50)), 55 * math.sin(rad(50))),
                     k=3.0, onyuk=13, yuz=(52, 78), tel=1.25, tur=9),
    "fren": dict(ad="Fren", x=0, strok=13, temas=7.5, P=(15, 69), k=2.0, onyuk=10, tpu=40, yuz=(52, 78), tel=1.4, tur=9),
    "gaz": dict(ad="Gaz", x=100, strok=25, P=(15, 69), k=0.8, onyuk=12, yuz=(45, 90), tel=1.0, tur=11),
}


def on_pim(c, aci):
    t = rad(aci)
    v, u = c["P"]
    return MIL[0] + u * math.sin(t) + v * math.cos(t), MIL[1] + u * math.cos(t) - v * math.sin(t)


def kinematik(c, aci, d=0):
    """Ön pim, arka pim, yay hattı boyu, yönü ve hattın mile dik uzaklığı."""
    p, r = on_pim(c, aci), c["delik"][d]
    y, z = r[0] - p[0], r[1] - p[1]
    L = math.hypot(y, z)
    kol = ((p[1] - MIL[1]) * y - (p[0] - MIL[0]) * z) / L
    return p, r, L, (y / L, z / L), kol


for _ad, _c in PEDAL.items():
    _c["bas"] = BIRAK + _c["strok"]
    _c["delik"] = [ARKA0]
PEDAL["debriyaj"]["delik"] = debriyaj_delikleri()
for _ad, _c in PEDAL.items():
    _c["arka0"] = 10 + 4 + HUCRE_L + TPU_L if _ad == "fren" else 16.0      # yay oturağının arkası, pimden
    if _ad == "fren":
        _c["boru"] = kinematik(_c, BIRAK + _c["temas"])[2] - GOVDE_UC      # bu açıda yay başına dayanır
        _c["cubuk"] = GOVDE_UC + _c["boru"] - (_c["arka0"] + 2) - 1
    else:
        _Lm = min(kinematik(_c, _c["bas"], d)[2] for d in range(len(_c["delik"])))
        _c["boru"] = _Lm - GOVDE_UC - 1
        _c["cubuk"] = _Lm - 13
    _c["serbest"] = kinematik(_c, BIRAK)[2] - _c["arka0"] - PUL_K - SOMUN0 - SOMUN_K - AYAR0 + _c["onyuk"]
    _c["kaldirac"] = 46 + _c["yuz"][1] / 2


def durum(c, aci, d=0, g=AYAR0):
    """(TPU ezilmesi, yay boyu)"""
    L = kinematik(c, aci, d)[2]
    ez = max(0.0, GOVDE_UC + c["boru"] - L) if "tpu" in c else 0.0
    return ez, L - (c["arka0"] - ez) - PUL_K - SOMUN0 - SOMUN_K - g


def kuvvet(c, aci, d=0, g=AYAR0):
    """Pedal yüzünün ortasındaki TEMSİLİ kuvvet (N); sürtünme yok."""
    ez, y = durum(c, aci, d, g)
    f = c["k"] * (c["serbest"] - y)
    if ez:
        f += c["tpu"] * (ez + .06 * ez * ez)
    return f * kinematik(c, aci, d)[4] / c["kaldirac"]


# --- çizim yardımcıları ----------------------------------------------------
def silx(r, x0, x1, y=0.0, z=0.0):
    return Plane((x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(Circle(r), x1 - x0)


def silz(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * extrude(Circle(r), z1 - z0)


def kutu(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def yan_levha(sekil, x0, x1):
    return Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(sekil, x1 - x0)


def daire(r, y, z):
    return Pos(y, z) * Circle(r)


def dikd(y0, y1, z0, z1):
    return Pos((y0 + y1) / 2, (z0 + z1) / 2) * Rectangle(y1 - y0, z1 - z0)


def sar(*s):
    return make_hull([e for q in s for e in q.edges()])


def vida_x(r, x0, x1, y, z, bas_r, bas_h):
    somun = Plane((x0 - bas_h, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(RegularPolygon(bas_r, 6), bas_h)
    return silx(r, x0, x1, y, z) + silx(bas_r, x1, x1 + bas_h, y, z) + somun


def vidali(r, z0, z1, adim=2.0, der=.6):
    """Diş görünümü veren halkalı silindir (gerçek helis değil)."""
    n = int((z1 - z0) / adim)
    p = [(0, z0), (r, z0)]
    for i in range(n):
        p += [(r - der, z0 + (i + .5) * adim), (r, z0 + (i + 1) * adim)]
    p += [(r, z1)] if p[-1][1] < z1 - 1e-6 else []
    p += [(0, z1)]
    return revolve(Plane.XZ * make_face(Polyline(*p, close=True)), Axis.Z)


def kol_sekli(c):
    v, u = c["P"]
    zarf = Sketch() + sar(daire(11, 0, 0), daire(9, 0, 76))
    return zarf + sar(daire(7, v, u), daire(9, 0, min(u, 65)))


def dayama_yerleri(c):
    """Kolu iki uçta tutan enine çubukların mile göre (y, z) yeri; kola tam değerler."""
    s = kol_sekli(c)

    def uzak(v, u):
        return s.distance_to(Vertex(v, u, 0))

    def bul(f):                    # f(0) kolda, f(1) uzakta
        a, b = 0.0, 1.0
        for _ in range(40):
            m = (a + b) / 2
            a, b = (m, b) if uzak(*f(m)) < 4.0 else (a, m)
        return f(b)

    on = bul(lambda q: (-25 * q, 24))
    arka = bul(lambda q: (18, 40 - 25 * q)) if c["P"][0] > 20 else bul(lambda q: (25 * q, 24))

    def don(p, aci):
        t = rad(aci)
        return p[1] * math.sin(t) + p[0] * math.cos(t), p[1] * math.cos(t) - p[0] * math.sin(t)
    return don(on, BIRAK), don(arka, c["bas"])


def ray():
    kesit = Rectangle(20, 20) - Circle(2.5)
    for a in range(4):
        kesit -= Rot(0, 0, 90 * a) * (Pos(0, 9) * Rectangle(6, 2.02) + Pos(0, 6.5) * Rectangle(9, 3))
    r = Plane((-155, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(kesit, 310)
    return [Pos(0, s * 70.5, -10) * r for s in (-1, 1)]


# Gruplar: sabit, kol, on, somun, arka, pul, yay, tpu, pim (seçilen delikteki arka pim)
def parcalar(ped):
    c, P = PEDAL[ped], []
    y0 = MIL[0]

    def ekle(k, ad, renk, grup, pat, s):
        P.append(dict(k=k, ad=ad, renk=renk, grup=grup, pat=pat, s=s))

    # Taban
    t = extrude(RectangleRounded(56, 155, 6), TABAN_K)
    for s in (-1, 1):
        t += Pos(0, s * 70.5, 0) * extrude(RectangleRounded(81, 14, 6.9), TABAN_K)
        for sx in (-1, 1):
            t -= silz(2.75, -1, 9, sx * 33.5, s * 70.5)
            t -= kutu(sx * 21 - 4.15, sx * 21 + 4.15, y0 - 9.15, y0 + 25.15, -1, 9)
            t -= kutu(sx * 21 - 4.15, sx * 21 + 4.15, y0 - 14.15, y0 + 30.15, -1, 4.15)
            t -= silz(1.65, -1, 9, sx * 21, ARKA0[0])
    ekle("taban", "Taban", "#3b4048", "sabit", (0, 0, -18), t)

    # Kulaklar
    orta = rad((BIRAK + c["bas"]) / 2)
    sy, sz = y0 + MIK_R * math.sin(orta), MIL[1] + MIK_R * math.cos(orta)
    day = [(y0 + a, MIL[1] + b) for a, b in dayama_yerleri(c)]
    ust = Sketch() + sar(daire(13, *MIL), daire(11, sy, sz), *[daire(7.5, *q) for q in day])
    ayak = Sketch() + sar(dikd(y0 - 9, y0 + 25, 8.2, 9), daire(13, *MIL)) + dikd(y0 - 9, y0 + 25, 3, 9) + dikd(y0 - 14, y0 + 30, 0, 4)
    fren = ped == "fren"
    for sx, k, ad in ((-1, "kulak_sol", "Sol kulak"), (1, "kulak_sag", "Sağ kulak (sensörlü)")):
        x0, x1 = (KULAK_IC, KULAK_DIS) if sx > 0 else (-KULAK_DIS, -KULAK_IC)
        s = yan_levha(ust + ayak, x0, x1) - silx(6, x0 - 1, x1 + 1, *MIL)
        s -= silx(8, 20, 26, *MIL) if sx > 0 else silx(8, -26, -20, *MIL)
        for q in day:
            s -= silx(2.55, x0 - 1, x1 + 1, *q)
        if sx > 0:
            s -= kutu(16, 26, sy - 3.5, sy + 3.5, sz - 3.5, sz + 3.5)
        ekle(k, ad, "#2f7fd1", "sabit", (sx * 42, 0, 0), s)
        bx = 20 if sx > 0 else -25
        rul = silx(8, bx, bx + 5, *MIL) - silx(4, bx - 1, bx + 6, *MIL)
        if fren:
            for q in (bx - .01, bx + 4.51):
                rul -= silx(6.8, q, q + .5, *MIL) - silx(5.2, q, q + .5, *MIL)
        ekle("yatak_" + k[6:], "688ZZ rulman (8x16x5)" if fren else "Basılmış burç (8x16x5)", "#e8c33a" if fren else "#f0e2c4",
             "sabit", (sx * 62, 0, 0), rul)
        ekle("bilezik_" + k[6:], "Mil bileziği", "#8d949c", "sabit", (sx * 80, 0, 0),
             silx(6, 25.2, 31.2, *MIL) - silx(4, 25, 32, *MIL) if sx > 0 else silx(6, -31.2, -25.2, *MIL) - silx(4, -32, -25, *MIL))
    for q, k, ad, pat in ((day[0], "dayama_on", "Bırakma dayaması", (0, -45, 20)), (day[1], "dayama_arka", "Basma dayaması", (0, 34, 14))):
        ekle(k, ad, "#4a5058", "sabit", pat, silx(4, -16.9, 16.9, *q) - silx(2.55, -17, 17, *q))
        ekle("civata_" + k[7:], "Dayama cıvatası (M5)", "#9aa1a9", "sabit", (74, *pat[1:]), vida_x(2.5, -KULAK_DIS, KULAK_DIS, *q, 4.25, 3.5))

    ekle("mil", "8 mm düz mil", "#eef1f4", "kol", (0, -38, -14), silx(4, -32, 32))

    # Kollar
    kg = kol_sekli(c)
    yari = rad(c["strok"] / 2)
    for sx, k, ad in ((-1, "kol_sol", "Sol kol"), (1, "kol_sag", "Sağ kol (mıknatıslı)")):
        x0, x1 = (KOL_IC, KOL_DIS) if sx > 0 else (-KOL_DIS, -KOL_IC)
        s = yan_levha(kg, x0, x1) - silx(4, x0 - 1, x1 + 1) - silx(2.55, x0 - 1, x1 + 1, *c["P"])
        for u in (58, 77):
            s -= silx(2.05, x0 - 1, x1 + 1, 0, u)
        s -= Plane((sx * 12.5, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(Circle(1.25), 14)
        if sx > 0:
            for q in (-1, 1):
                s -= silx(MIK_D / 2, x1 - MIK_H, x1 + 1, MIK_R * math.sin(q * yari), MIK_R * math.cos(q * yari))
        ekle(k, ad, "#d8344f", "kol", (sx * 22, -30, 12), s)
    ekle("setskur", "Setskur (kolu mile kilitler)", "#6c737b", "kol", (0, -62, 12),
         [Plane((sx * 12.5, -4, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(Circle(1.25), 6) for sx in (-1, 1)])
    # Bırakılmışken arkadaki (S) mıknatıs sensörün önünde: gerilim yüksek. Basınca N gelir: gerilim düşer.
    for q, k, renk, ad in ((1, "miknatis_s", "#7d5cff", "Mıknatıs (S yüzü dışa)"), (-1, "miknatis_n", "#ff3b30", "Mıknatıs (N yüzü dışa)")):
        ekle(k, ad, renk, "kol", (33, -30, 12), silx(MIK_D / 2, KOL_DIS - MIK_H, KOL_DIS, MIK_R * math.sin(q * yari), MIK_R * math.cos(q * yari)))

    # Pedal yüzü
    g, h = c["yuz"]
    R, um = h * h / 36, 46 + h / 2
    yuz = yan_levha(daire(R, -21 + R, um) - daire(R - 6, -21 + R, um), -g / 2, g / 2)
    yuz = yuz & Plane((0, 0, um), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(RectangleRounded(g, h, 7), 30)
    yuz = yuz + kutu(-8.4, 8.4, -15.5, 4.5, 50, 84)
    for u in (58, 77):
        yuz -= silx(2.05, -10, 10, 0, u)
    ekle("yuz", "Pedal yüzü", "#23262b", "kol", (0, -75, 28), yuz)
    ekle("vida_yuz", "Pedal yüzü vidaları (M4)", "#9aa1a9", "kol", (72, -45, 24),
         [vida_x(2, -KOL_DIS, KOL_DIS, 0, u, 3.5, 3) for u in (58, 77)])
    ekle("pim_on", "Yayın ön pimi (M5)", "#9aa1a9", "kol", (84, 10, 22), vida_x(2.5, -KOL_DIS, KOL_DIS, *c["P"], 4.25, 3.5))

    # Yay başı: göz + vidalı gövde. Somun döndükçe yayın ön yüzünü iter.
    on = silx(7, -8, 8) + kutu(-8, 8, -5, 5, 0, 10.5) + vidali(9, 10, GOVDE_UC)
    on -= silx(2.55, -9, 9)
    on -= silz(4, 8, GOVDE_UC + 1)
    ekle("yay_basi", "Vidalı yay başı", "#1d9a8a", "on", (0, 0, -12), on)
    ekle("cubuk", "Kılavuz çubuk", "#dfe3e8", "on", (0, 0, 34), silz(4, 8, c["cubuk"]))
    som = silz(16, 0, SOMUN_K) - silz(9.05, -1, SOMUN_K + 1)
    for a in range(8):
        som -= Rot(0, 0, 45 * a + 22.5) * Pos(16.6, 0, 0) * silz(2, -1, SOMUN_K + 1)
    ekle("somun", "Ön gerilim somunu (elle döner)", "#ff5fa2", "somun", (0, 0, 14), som)

    # Arka taraf: yerel z arka pimden öne bakar
    boru = silz(7, 0, c["boru"] - c["arka0"])
    if fren:
        hucre0 = 14.0
        ar = silx(7, -8, 8) + kutu(-8, 8, -7, 7, 0, 10.5) + silz(17, 10, c["arka0"] + 6) - silx(2.55, -9, 9)
        ar -= silz(14.7, hucre0, 200)
        ar -= kutu(-20, 20, -9, 9, hucre0 + 2, c["arka0"] - 3)       # yandan görünen pencere
        ekle("arka_yuva", "TPU yuvası", "#1d9a8a", "arka", (0, 0, 14), ar)
        ekle("hucre", "Yük hücresi yeri (şimdilik dolgu)", "#b9e34b", "arka", (0, 0, 40), silz(12.5, hucre0, hucre0 + HUCRE_L))
        ekle("piston", "İtici (yay oturağı + boru)", "#15756a", "pul", (0, 0, 96), silz(14.4, 0, PUL_K) + boru - silz(4.3, 2, 200))
        ekle("tpu", "TPU baskı parça", "#ff9500", "tpu", (0, 0, 68), silz(TPU_R, 0, TPU_L))
    else:
        ar = silx(7, -8, 8) + kutu(-8, 8, -5, 5, 0, 16.5) + Pos(0, 0, 16) * (silz(13.5, 0, PUL_K) + silz(7, 0, c["boru"] - 16))
        ar -= silx(2.55, -9, 9)
        ar -= silz(4.3, 12, 200)
        ekle("arka_yuva", "Arka yay oturağı", "#1d9a8a", "arka", (0, 0, 14), ar)

    # Arka destek
    a0, D = ARKA0[0], c["delik"]
    ds = kutu(-26, 26, a0 - 8, a0 + 13, TABAN_K, 12)
    g2 = Sketch() + sar(dikd(a0 - 8, a0 + 13, 12.5, 13), *[daire(7, *q) for q in D]) + dikd(a0 - 8, a0 + 13, TABAN_K, 13)
    for x0, x1 in ((8.5, 15), (-15, -8.5)):
        ds += yan_levha(g2, x0, x1)
    for q in D:
        ds -= silx(2.55, -20, 20, *q)
    for sx in (-1, 1):
        ds -= silz(2.05, 5, 14, sx * 21, a0)
    ekle("arka_destek", "Arka destek" + (" (3 delikli)" if len(D) > 1 else ""), "#7a52b3", "sabit", (0, 60, 0), ds)
    ekle("pim_arka", "Arka pim (M5)", "#9aa1a9", "pim", (60, 60, 0), vida_x(2.5, -15, 15, 0, 0, 4.25, 3.5))
    ekle("vida_destek", "Destek vidaları (M4)", "#9aa1a9", "sabit", (0, 60, 32),
         [silz(1.65, 1, 12, sx * 21, a0) + silz(3.5, 12, 15, sx * 21, a0) for sx in (-1, 1)])
    ekle("vida_profil", "Profil vidaları (M5) ve T somun", "#9aa1a9", "sabit", (0, 0, 40),
         [silz(2.5, -4.9, TABAN_K, a * 33.5, b * 70.5) + silz(4.5, TABAN_K, TABAN_K + 4, a * 33.5, b * 70.5)
          + kutu(a * 33.5 - 5, a * 33.5 + 5, b * 70.5 - 4.2, b * 70.5 + 4.2, -4.9, -2.1) for a in (-1, 1) for b in (-1, 1)])

    # Sensör
    x0 = KOL_DIS + SENSOR_BOSLUK
    ekle("sensor", "SS49E hall sensörü (sabit)", "#111111", "sabit", (52, 0, 30), kutu(x0, x0 + 1.5, sy - 2, sy + 2, sz - 1.5, sz + 1.5))
    ekle("bacak", "Sensör bacakları", "#d9b44a", "sabit", (56, 0, 30),
         [kutu(x0 + 1.5, 25, sy + q - .22, sy + q + .22, sz - .2, sz + .2) for q in (-1.27, 0, 1.27)])
    ekle("kart", "Sensör kartı", "#2aa84a", "sabit", (62, 0, 30), kutu(25, 26.6, sy - 8, sy + 8, sz - 7, sz + 8))
    return P


def yay_yap(c, L):
    tel, tur = c["tel"], c["tur"]
    h = L - 2 * tel - .1
    yol = Pos(0, 0, tel + .05) * Helix(h / tur, h, 11.1)
    return sweep(Plane(yol @ 0, z_dir=yol % 0) * Circle(tel), yol, frame=SweepFrame.FRENET)


YAY = dict(k="yay", ad="Geri itme yayı", renk="#f2f2f2", grup="yay", pat=(0, 0, 78))


def yerlesim(c, aci, d=0, g=AYAR0):
    p, r, L, (ay, az), _ = kinematik(c, aci, d)
    ez, yl = durum(c, aci, d, g)
    on = Location(Plane((0, *p), x_dir=(1, 0, 0), z_dir=(0, ay, az)))
    arka = Location(Plane((0, *r), x_dir=(1, 0, 0), z_dir=(0, -ay, -az)))
    G = dict(sabit=Location(), kol=Pos(0, *MIL) * Rot(-aci, 0, 0), on=on, arka=arka, pim=Pos(0, *r),
             somun=on * Pos(0, 0, SOMUN0 + g), yay=on * Pos(0, 0, SOMUN0 + SOMUN_K + g),
             tpu=arka * Pos(0, 0, 14 + HUCRE_L), pul=arka * Pos(0, 0, c["arka0"] - ez))
    return G, ez, yl


def liste(s):
    return s if isinstance(s, list) else [s]


def montaj(c, P, aci, d=0, g=AYAR0):
    G, ez, yl = yerlesim(c, aci, d, g)
    out = []
    for q in P:
        ss = liste(q["s"])
        if q["grup"] == "tpu":     # hacmi koruyarak kısalır
            ss = [silz(TPU_R * math.sqrt(TPU_L / (TPU_L - ez)), 0, TPU_L - ez)]
        out.append((q, [G[q["grup"]] * s for s in ss]))
    return out + [(YAY, [G["yay"] * yay_yap(c, yl)])]


def cakisma(M, hepsi):
    """Çiftlerin ortak hacmi (mm3). hepsi=False: birlikte duran grupları yeniden denetlemez."""
    kati = [(q, s, s.bounding_box()) for q, ss in M for s in ss]
    kotu, n = [], 0
    for (a, sa, ba), (b, sb, bb) in itertools.combinations(kati, 2):
        if not hepsi and a["grup"] == b["grup"]:
            continue
        if any(getattr(ba.max, e) <= getattr(bb.min, e) or getattr(bb.max, e) <= getattr(ba.min, e) for e in "XYZ"):
            continue
        n += 1
        o = sa & sb
        v = 0 if o is None else sum(x.volume for x in (o if isinstance(o, (list, ShapeList)) else [o]))
        if v > .01:
            kotu.append((a["k"], b["k"], round(v, 2)))
    return n, kotu


def denetle(ped):
    """Bir pedalı bütün delik, ön gerilim ve açılarda denetler."""
    c, P, yaz, hata = PEDAL[ped], parcalar(ped), [], False
    P = P + [dict(k="profil", grup="ray", s=ray())]
    for q in P:
        for s in liste(q["s"]):
            if not (s.is_valid and len(s.solids()) == 1):
                yaz.append(f"UYARI {q['k']} geçersiz ya da {len(s.solids())} parça")
                hata = True
    top = 0
    for d in range(len(c["delik"])):
        for g in (0, AYAR0, AYAR_MAX):
            for i in range(6 if g == AYAR0 else 2):
                aci = BIRAK + c["strok"] * i / (5 if g == AYAR0 else 1)
                M = montaj(c, P[:-1], aci, d, g) + [(P[-1], P[-1]["s"])]
                n, kotu = cakisma(M, hepsi=(d == 0 and i == 0 and g == AYAR0))
                top += 1
                if kotu:
                    hata = True
                    yaz.append(f"delik {d} ayar {g} açı {aci - BIRAK:.1f}: {kotu}")
    yaz.append(f"{ped}: {top} konum denetlendi, " + ("SORUN VAR" if hata else "çakışma yok"))
    return hata, "\n".join(yaz)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    hata = False
    with ProcessPoolExecutor(3) as ex:
        for h, y in ex.map(denetle, PEDAL):
            print(y)
            hata |= h
    for ad, c in PEDAL.items():
        for d in range(len(c["delik"])):
            F = [kuvvet(c, BIRAK + c["strok"] * i / 50, d) for i in range(51)]
            m = max(range(51), key=F.__getitem__)
            yl = [durum(c, a, d, g)[1] for a in (BIRAK, c["bas"]) for g in (0, AYAR_MAX)]
            print(f"{ad} delik {d}: baş {F[0]:.0f}, tepe {F[m]:.0f} (yolun %{m * 2}), son {F[-1]:.0f} N temsili; "
                  f"yay boyu {max(yl):.0f}-{min(yl):.0f} mm, sıkı boyu {2 * c['tel'] * c['tur'] + 2 * c['tel']:.0f}")

    # STEP + STL + görüntüleyici verisi
    geo, kayit, veri, ust = {}, {}, [], []

    def bilesik(ad, renk, ss, x):
        r = []
        for i, s in enumerate(ss):
            k = Pos(x, 0, 0) * s.solids()[0]
            k.label, k.color = ad + (f" {i + 1}" if len(ss) > 1 else ""), Color(renk)
            r.append(k)
        return r

    def ag(ss):
        v, f = [], []
        for s in ss:
            vs, fs = s.tessellate(.1, .3)
            b = len(v) // 3
            v += [round(c, 2) for p in vs for c in (p.X, p.Y, p.Z)]
            f += [i + b for t in fs for i in t]
        h = hashlib.md5(json.dumps([v, f]).encode()).hexdigest()[:8]
        geo[h] = [v, f]
        return h

    for ad, c in PEDAL.items():
        P = parcalar(ad)
        cocuk = [k for q, ss in montaj(c, P, BIRAK) for k in bilesik(q["ad"], q["renk"], ss, c["x"])]
        ust.append(Compound(label=c["ad"], children=cocuk))
        yl0 = durum(c, BIRAK)[1]
        for q in P + [dict(YAY, s=yay_yap(c, yl0))]:
            veri.append({k: v for k, v in q.items() if k != "s"} | dict(ped=ad, g=ag(liste(q["s"]))))
        kayit[ad] = {k: v for k, v in c.items()} | dict(yl0=yl0)
    rr = ray()
    ust += bilesik("Alüminyum profil", "#c3c8ce", rr, 0)
    veri.append(dict(k="profil", ad="Alüminyum profil", renk="#c3c8ce", grup="ray", pat=(0, 0, -45), ped="", g=ag(rr)))
    c = Compound(label="Pedal seti kavramı", children=ust)
    export_step(c, os.path.join(BURASI, "pedal_seti.step"))
    export_stl(c, os.path.join(BURASI, "pedal_seti.stl"), tolerance=.1, angular_tolerance=.3)
    sabit = dict(BIRAK=BIRAK, MIL=MIL, GOVDE_UC=GOVDE_UC, SOMUN0=SOMUN0, SOMUN_K=SOMUN_K, AYAR0=AYAR0, AYAR_MAX=AYAR_MAX,
                 PUL_K=PUL_K, TPU_L=TPU_L, TPU0=14 + HUCRE_L)
    json.dump(dict(sabit=sabit, pedal=kayit, geo=geo, parca=veri), open(os.path.join(BURASI, "parcalar.json"), "w"),
              ensure_ascii=False, separators=(",", ":"))
    sys.exit(hata)
