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
TABAN_K = 8.0
KOL_IC, KOL_DIS = 8.5, 16.5
KULAK_IC, KULAK_DIS = 17.0, 25.0
MIK_R, MIK_D, MIK_H, SENSOR_BOSLUK = 28.0, 6.0, 3.0, 3.0
TPU_L, TPU_R, HUCRE_L, ITICI_R = 22.0, 11.5, 10.0, 13.0   # frende TPU boyu, yarıçapı ve yük hücresine ayrılan boşluk

# --- PEDAL YÜZÜ AÇISI: basılmazken yüz dikeyden kaç derece uzağa yatar -------
# Her kademenin yüzün arkasındaki blokta kendi delik çifti var; kolun (0, 58) ve (0, 77) delikleri değişmez.
# L: kademenin alt deliği, bloktaki (v, u - 58) yeri. Üst delik 19 mm yukarıda, kademe açısı kadar yatık.
YATIS = [dict(aci=10, L=(2.5, -2.0)), dict(aci=20, L=(-4.0, -3.0)), dict(aci=30, L=(3.0, 5.0))]
YAT0 = 1                           # varsayılan kademe
YUZ_ARKA = -21.8                   # yüz levhasının arkası (bloktaki v)

# --- KART KUTUSU -----------------------------------------------------------
KART_X, KART_Y, KART_K = 70.0, 50.0, 1.6    # delikli kart; boyu değişirse kutu buna göre büyür
KART_SUTUN, KART_SATIR = 24, 18             # delik sayısı (2,54 aralık)
EK_YER = 49.0                               # ileride eklenecek ATmega328P devresi için boş bölme
ARKA_BOSLUK = 22.0                          # kart ile çıkış paneli arası

# --- AMORTİSÖR (Mali'nin 87 mm'lik RC amortisörü, 4 adet) ------------------
# Kumpasla ölçülen: açık 96,8 ve basılı 74,0 (dıştan dışa), yay dış çapı 16,6,
# siyah uç deliği 5,0 / kalınlığı 3,8, pirinç uç deliği 3,0 / burç boyu 5,7.
AM_ACIK, AM_BASILI = 96.8, 74.0
# Tam açıkken deliklerin iç kenarları arası 82-84: pirinç burç yaklaşık 2 mm oynuyor.
IC_KISA, IC_UZUN = 82.0, 84.0
DELIK_R = 2.5 + 1.5                # iki deliğin yarıçapları: iç kenardan merkeze
LA = IC_KISA + DELIK_R             # merkezden merkeze açık boyun en kısası; yay bundan sonra kesin iter
LB = IC_UZUN + DELIK_R - (AM_ACIK - AM_BASILI)         # dibe vurma boyunun en uzunu; ikisi de kötü durum
YAY_CAP, TEL = 16.6, 1.24          # tel kalınlığı fotoğraftan
L0 = 85.0                          # pedal bırakılmışken delikten deliğe boy
PAY = 2.5                          # basılıyken dibe vurmadan önce kalması gereken en az pay
YAN = 25.2                         # kolun dışına takılan amortisörün x yeri
YAY_ON, YAY_ARKA = 17.0, 13.0      # yayın oturduğu yerler (siyah / pirinç uç merkezinden)
K_YAY, ON_YUK = 0.6, 5.0           # TEMSİLİ: sertlik N/mm ve açıkken içindeki ön sıkışma mm

# P: amortisörün siyah ucunun koldaki (v, u) yeri. h: pirinç ucun mile göre yüksekliği. x: amortisörlerin yeri
PEDAL = {
    "debriyaj": dict(ad="Debriyaj", x=-100, strok=22, P=(56 * math.cos(rad(52)), 56 * math.sin(rad(52))), h=(30, 41, 52),
                     yer=(-YAN, YAN), yuz=(52, 78)),
    "fren": dict(ad="Fren", x=0, strok=13, temas=7.5, P=(15, 69), h=(20,), yer=(-YAN,), tpu=90, itU=44, itV=16, yuz=(52, 78)),
    "gaz": dict(ad="Gaz", x=100, strok=23, P=(12, 42), h=(0,), yer=(0,), yuz=(45, 90)),
}


def don(p, aci):
    """Kol eksenindeki (v, u) noktasının mile göre (y, z) yeri."""
    t = rad(aci)
    return p[1] * math.sin(t) + p[0] * math.cos(t), p[1] * math.cos(t) - p[0] * math.sin(t)


def kinematik(c, aci, d=0):
    """Ön pim, arka pim, delikten deliğe boy, yön ve hattın mile dik uzaklığı."""
    y, z = don(c["P"], aci)
    p, r = (MIL[0] + y, MIL[1] + z), c["delik"][d]
    a, b = r[0] - p[0], r[1] - p[1]
    L = math.hypot(a, b)
    return p, r, L, (a / L, b / L), (z * a - y * b) / L


def yuz_yeri(aci, j):
    """Yüz bloğunun kökünün mile göre (y, z) yeri ve dikeyden açısı."""
    T, L = YATIS[j]["aci"] - BIRAK, YATIS[j]["L"]
    dv, du = don(L, T)
    return *don((-dv, 58 - du), aci), aci + T


def kaldirac(c, j):
    """Yüzün ortasına dik basan ayağın mile uzaklığı."""
    return c["yuz"][1] / 2 - 12 - YATIS[j]["L"][1] + 58 * math.cos(rad(YATIS[j]["aci"] - BIRAK))


def itici(c, aci):
    """Fren iticisinin yüzünün TPU ekseni boyunca en ileri noktası."""
    e = c["eksen"]
    return max(sum(a * b for a, b in zip(don((c["itV"], c["itU"] + q), aci), e)) for q in (-ITICI_R, ITICI_R))


for _ad, _c in PEDAL.items():
    _c["bas"] = BIRAK + _c["strok"]
    _y, _z = don(_c["P"], BIRAK)
    _c["delik"] = [(MIL[0] + _y + math.sqrt(L0 ** 2 - (h - _z) ** 2), MIL[1] + h) for h in _c["h"]]
    if "tpu" in _c:
        _o = rad((BIRAK + _c["temas"] + _c["bas"]) / 2)
        _c["eksen"] = (math.cos(_o), -math.sin(_o))
        _c["s0"] = itici(_c, BIRAK + _c["temas"])                 # TPU ön yüzü
        _m = don((_c["itV"], _c["itU"]), math.degrees(_o))
        _c["yan0"] = _m[0] * math.sin(_o) + _m[1] * math.cos(_o)   # eksenin dik uzaklığı


def ezilme(c, aci):
    return max(0.0, itici(c, aci) - c["s0"]) if "tpu" in c else 0.0


def kuvvet(c, aci, d=0, j=YAT0):
    """Pedal yüzünün ortasındaki TEMSİLİ kuvvet (N); sürtünme ve yağ direnci yok."""
    _, _, L, _, kol = kinematik(c, aci, d)
    m = len(c["yer"]) * K_YAY * (LA - L + ON_YUK) * kol
    ez = ezilme(c, aci)
    return (m + c.get("tpu", 0) * (ez + .06 * ez * ez) * c.get("yan0", 0)) / kaldirac(c, j)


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
    arka = bul(lambda q: (18, 40 - 25 * q)) if c["P"][0] > 20 else bul(lambda q: (25 * q, 18))

    return don(on, BIRAK), don(arka, c["bas"])


def ray():
    kesit = Rectangle(20, 20) - Circle(2.5)
    for a in range(4):
        kesit -= Rot(0, 0, 90 * a) * (Pos(0, 9) * Rectangle(6, 2.02) + Pos(0, 6.5) * Rectangle(9, 3))
    r = Plane((-155, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(kesit, 310)
    return [Pos(0, s * 70.5, -10) * r for s in (-1, 1)]


# Gruplar: sabit, kol, on (amortisörün siyah ucu), arka (pirinç ucu), yay, tpu, pim (seçilen delikteki arka pim)
def parcalar(ped):
    c, P = PEDAL[ped], []
    y0 = MIL[0]

    def ekle(k, ad, renk, grup, pat, s):
        P.append(dict(k=k, ad=ad, renk=renk, grup=grup, pat=pat, s=s))

    # Arka ayağın taban üstündeki (y0, y1) yeri ve vidaları
    ay0, ay1, ay_vida = {"debriyaj": (28, 74, (34, 58)), "fren": (-9, 70, (0, 58)), "gaz": (14, 38, (26,))}[ped]

    # Taban
    t = extrude(RectangleRounded(56, 155, 6), TABAN_K)
    for s in (-1, 1):
        t += Pos(0, s * 70.5, 0) * extrude(RectangleRounded(81, 14, 6.9), TABAN_K)
        for sx in (-1, 1):
            t -= silz(2.75, -1, 9, sx * 33.5, s * 70.5)
            t -= kutu(sx * 21 - 4.15, sx * 21 + 4.15, y0 - 9.15, y0 + 25.15, -1, 9)
            t -= kutu(sx * 21 - 4.15, sx * 21 + 4.15, y0 - 14.15, y0 + 30.15, -1, 4.15)
            for q in ay_vida:
                t -= silz(1.65, -1, 9, sx * 21, q)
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
        if fren:       # iticinin gömme vidası
            s -= silx(2.05, x0 - 1, x1 + 1, 0, c["itU"])
            s -= silx(3.6, 13.4, 17, 0, c["itU"]) if sx > 0 else silx(3.6, -17, -13.4, 0, c["itU"])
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
    R, um, on = h * h / 36, h / 2 - 12, YUZ_ARKA - 6      # blok ekseni: başlangıç koldaki (0, 58) deliği hizası
    yuz = yan_levha(daire(R, on + R, um) - daire(R - 6, on + R, um), -g / 2, g / 2)
    yuz = yuz & Plane((0, 0, um), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(RectangleRounded(g, h, 7), 60)
    dlk = []
    for q in YATIS:
        dv, du = don((0, 19), BIRAK - q["aci"])
        dlk += [q["L"], (q["L"][0] + dv, q["L"][1] + du)]
    yuz = yuz + yan_levha(Sketch() + sar(*[daire(4.5, *q) for q in dlk], dikd(YUZ_ARKA - 1.5, YUZ_ARKA + 1, 2, 27)), -8.4, 8.4)
    for q in dlk:
        yuz -= silx(2.05, -10, 10, *q)
    if fren:                       # her kademede amortisör cıvatasının geçtiği yer
        for q in YATIS:
            dv, du = don((c["P"][0], c["P"][1] - 58), BIRAK - q["aci"])
            yuz -= silx(3.1, -10, 10, q["L"][0] + dv, q["L"][1] + du)
            # iticiye 0,5 mm boşluk
            iz = kutu(-10, 10, -5.5, c["itV"] - 3, c["itU"] - 6, c["itU"] + 5.2) + kutu(-14, 14, c["itV"] - 5.5, c["itV"] + .5, c["itU"], c["itU"] + ITICI_R + .5)
            yuz -= Pos(0, *q["L"]) * Rot(q["aci"] - BIRAK, 0, 0) * Pos(0, 0, -58) * iz
    ekle("yuz", "Pedal yüzü (3 açı kademeli)", "#23262b", "yuz", (0, -75, 28), yuz)
    ekle("vida_yuz", "Pedal yüzü vidaları (M4)", "#9aa1a9", "kol", (72, -45, 24),
         [vida_x(2, -KOL_DIS, KOL_DIS, 0, u, 3.5, 3) for u in (58, 77)])

    # Amortisörler. Yerel z: siyah uçta (on) arkaya, pirinç uçta (arka) öne bakar.
    n = len(c["yer"])
    def cok(f):
        return [f(x) for x in c["yer"]]

    def govde(x):
        s = Pos(x, 0, 0) * (kutu(-1.9, 1.9, -4.3, 4.3, 0, 6) + silx(4.3, -1.9, 1.9) + silz(3, 5, 14) + silz(5.6, 13, 47.6) + silz(8.4, 14, YAY_ON))
        return s - Pos(x, 0, 0) * (silx(2.5, -3, 3) + silz(1.55, 20, 60))

    def kapak(x):
        return Pos(x, 0, 5.7) * extrude(RegularPolygon(7.1, 8, major_radius=False), 7.3) - Pos(x, 0, 0) * silz(3, 0, 20)

    def alt(x):
        s = Pos(x, 0, 0) * (silx(4.4, -2.2, 2.2) + silz(2.6, 3, 8) + silz(5, 7.5, 10.6) + silz(8.4, 10.6, YAY_ARKA))
        return s - Pos(x, 0, 0) * (silx(2.4, -3, 3) + silz(1.5, 7, 14))

    ekle("am_govde", "Amortisör gövdesi", "#2b2e33", "on", (0, 0, 10), cok(lambda x: govde(x) - kapak(x)))
    ekle("am_kapak", "Amortisör kapağı", "#d5dae0", "on", (0, 0, 10), cok(kapak))
    ekle("am_alt", "Amortisörün pirinç burçlu ucu", "#2b2e33", "arka", (0, 0, 20), cok(alt))
    ekle("am_burc", "Pirinç burç (3 mm delik)", "#d9b44a", "arka", (0, 0, 20),
         cok(lambda x: silx(2.4, x - 2.85, x + 2.85) - silx(1.5, x - 3, x + 3)))
    ekle("am_mil", "Amortisör mili", "#dfe3e8", "arka", (0, 0, 20), cok(lambda x: Pos(x, 0, 0) * silz(1.5, 7, 47)))

    # Ön pim (M5) ve arka pim (M3): amortisör iki kolun arasındaysa boşluğu, dışındaysa çıkıntıyı ara parçaları doldurur
    def pim(r, yari, bas_r, bas_h, dis):
        """r: vida, yari: amortisör ucunun yarı kalınlığı, dis: kolun / desteğin dış yüzü"""
        if c["yer"] == (0,):
            a, b, ara = -dis, dis, [(yari, KOL_IC), (-KOL_IC, -yari)]
        else:
            a, b = -YAN - yari, (YAN + yari if n > 1 else dis)
            ara = [(-YAN + yari, -dis)] + ([(dis, YAN - yari)] if n > 1 else [])
        return a, b, ara

    v, u = c["P"]
    for k, ad, grup, pat, r, yari, br, bh, dis, kr, yer in (
            ("on", "Amortisörün ön cıvatası (M5)", "kol", (84, 10, 22), 2.5, 1.9, 4.25, 3.5, KOL_DIS, 4.0, (v, u)),
            ("arka", "Amortisörün arka vidası (M3)", "pim", (70, 40, 0), 1.5, 2.85, 2.75, 2.4, KOL_DIS, 3.5, (0, 0))):
        a, b, ara = pim(r, yari, br, bh, dis)
        ekle("pim_" + k, ad, "#9aa1a9", grup, pat, vida_x(r, a, b, *yer, br, bh))
        ekle("ara_" + k, "Ara parçası (baskı)", "#1d9a8a", grup, (pat[0] * .45, pat[1], pat[2]),
             [silx(kr, p, q, *yer) - silx(r + .05, p - 1, q + 1, *yer) for p, q in ara])

    # Arka destek
    D = c["delik"]
    ds = kutu(-26, 26, ay0, ay1, TABAN_K, 12)
    if fren:
        # TPU ekseninin arkasını tutan üçgen dayanak; amortisörün arka vidası da bundan geçer
        ex, ez_ = c["eksen"]
        def nokta(s, q=0.0):       # eksen boyunca s, eksene dik q (yukarı)
            return MIL[0] + ex * s - ez_ * (c["yan0"] + q), MIL[1] + ez_ * s + ex * (c["yan0"] + q)
        arka_s = c["s0"] + TPU_L + HUCRE_L
        TP = Location(Plane((0, *nokta(c["s0"])), x_dir=(1, 0, 0), z_dir=(0, ex, ez_)))
        c["tpu_yer"] = nokta(c["s0"])
        levha = make_face(Polyline(nokta(arka_s, -16.5), nokta(arka_s, 16.5), nokta(arka_s + 5, 16.5), nokta(arka_s + 5, -16.5), close=True))
        kule = Sketch() + sar(levha, dikd(ay0 + 2, ay1, TABAN_K, 13))
        ds += yan_levha(kule, -KOL_DIS, KOL_DIS)
        ds += TP * (silz(16.4, TPU_L - 8, TPU_L + HUCRE_L + 1) - silz(14.2, 0, TPU_L + HUCRE_L))
        ekle("hucre", "Yük hücresi yeri (şimdilik dolgu)", "#b9e34b", "sabit", (0, -14, 46), TP * silz(12.5, TPU_L, TPU_L + HUCRE_L))
        ekle("tpu", "TPU baskı parça", "#ff9500", "tpu", (0, -30, 62), silz(TPU_R, 0, TPU_L))
        it = Plane((0, c["itV"] - 5, c["itU"]), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * extrude(Circle(ITICI_R), 5)
        it += kutu(-8.4, 8.4, -5, c["itV"] - 4, c["itU"] - 5.5, c["itU"] + 4.7)
        ekle("itici", "Fren iticisi (TPU'ya basar)", "#15756a", "kol", (0, 30, 4), it - silx(2.05, -10, 10, 0, c["itU"]))
        ekle("vida_itici", "İtici vidası (M4, gömme)", "#9aa1a9", "kol", (60, 0, 4), vida_x(2, -13.5, 13.5, 0, c["itU"], 3.4, 3))
    else:
        prof = Sketch() + sar(dikd(ay0 + 3, ay1 - 3, TABAN_K, 13), *[daire(6.5, *q) for q in D])
        for x0, x1 in ((8.5, 16.5), (-16.5, -8.5)):
            ds += yan_levha(prof, x0, x1)
        if ped == "debriyaj":      # iki yanağı bağlayan perde
            ds += kutu(-8.5, 8.5, D[-1][0] - 5, D[-1][0] + 5, 11, D[-1][1])
    for q in D:
        ds -= silx(1.55, -20, 20, *q)
    for sx in (-1, 1):
        for q in ay_vida:
            ds -= silz(2.05, 5, 14, sx * 21, q)
    ekle("arka_destek", "Arka destek" + (" (3 delikli)" if len(D) > 1 else ""), "#7a52b3", "sabit", (0, 60, 0), ds)
    ekle("vida_destek", "Destek vidaları (M4)", "#9aa1a9", "sabit", (0, 60, 32),
         [silz(1.65, 1, 12, sx * 21, q) + silz(3.5, 12, 15, sx * 21, q) for sx in (-1, 1) for q in ay_vida])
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


def kutu_parcalari():
    """Kart kutusu; dünya ekseninde, arka profilin arkasında. Kart, FILTRE_KARTI.perf dizilimidir."""
    P = []

    def ekle(k, ad, renk, pat, s):
        P.append(dict(k=k, ad=ad, renk=renk, grup="kutu", pat=pat, s=s))

    KX0 = -36.0
    KX1, KY0 = KX0 + KART_X, 99.0
    KY1 = KY0 + KART_Y
    BX0, IX0, IX1 = KX0 - 11.4, KX0 - 1.5, KX1 + 3 + EK_YER       # dış yüz, yüksek bölmenin iç kenarları
    BX1, BY0, BY1 = IX1 + 10, 95.0, KY1 + ARKA_BOSLUK
    Z0, ZT, ZK, ZR, ZU = -19.5, -17.0, -12.0, -6.4, 8.4           # alt, iç taban, kart altı, ağız, üst
    D, ZKU = 2.4, ZK + KART_K

    def delik(sutun, satir):
        """Karttaki deliğin yeri: 0. satır pedallara, 0. sütun sağa bakar."""
        return (KX1 - (KART_X - (KART_SUTUN - 1) * 2.54) / 2 - sutun * 2.54,
                KY0 + (KART_Y - (KART_SATIR - 1) * 2.54) / 2 + satir * 2.54)

    # (ad, ilk delik, uç sayısı)
    giris = [("Gaz girişi (J1)", (4, 2), 3), ("Fren girişi (J2)", (12, 2), 3), ("Debriyaj girişi (J3)", (20, 2), 3)]
    cikis = [("Besleme (J4)", (2, 15), 2), ("Sinyal çıkışı (J5)", (12, 15), 3)]

    def xh(q, n, pay=0.0):         # JST-XH dik soketin dış ölçüsü
        (x, y), b = delik(*q), (n - 1) * 2.54
        return x - b - 2.45 - pay, x + 2.45 + pay, y - 2.9 - pay, y + 2.9 + pay

    # Gövde
    vida = [(x, y) for x in (BX0 + 4.2, BX1 - 4.2) for y in (KY0 + 3, KY1 + 3)]
    pvida = [BX0 + 6.4, KX1 + 1]                                  # panel vidalarının x yeri
    ax0, ax1 = BX0 + 11.4, KX1 - 4                                # panel arkasındaki açıklık
    g = kutu(BX0, BX1, BY0, BY1, Z0, ZR) - kutu(BX0 + D, BX1 - D, BY0 + D, BY1 - D, ZT, 0)
    for x, y in vida:
        x0, x1 = (BX0 + 1, x + 4) if x < 0 else (x - 4, BX1 - 1)
        g += kutu(x0, x1, y - 4, y + 4, ZT - 1, ZR)
    for x in pvida:
        g += kutu(x - 3.5, x + 3.5, BY1 - 9, BY1, ZT - 1, ZR)
    for x, sx in ((KX0, 1), (KX1, -1)):
        for y, sy in ((KY0, 1), (KY1, -1)):                       # kart köşe ayakları
            a, b = sorted((x - sx * 1.5, x + sx * 4)), sorted((y - sy * 1.4, y + sy * 2))
            g += kutu(*a, *b, ZT - 1, ZKU + 1) - kutu(KX0 - .2, KX1 + .2, KY0 - .2, KY1 + .2, ZK, 0)
    g += kutu(KX1 + 1.8, KX1 + 3, KY0 + 4, KY1 - 4, ZT - 1, ZT + 3)   # ek devre bölmesinin sınırı
    g += kutu(-58, 58, 82, BY0 + 1, ZR - 6, ZR)                   # kablo rafı
    for sx in (-1, 1):                                            # arka profile oturan kulaklar
        t = [sx * 42, sx * 58]
        g += kutu(min(t), max(t), 81.2, BY0, Z0, 5) + kutu(min(t), max(t), 61.5, BY0, .02, 5)
        g -= silz(2.75, -1, 6, sx * 50, 70.5)
    for _, q, n in giris:
        x = delik(*q)[0] - 1.27 * (n - 1)
        for sx in (-1, 1):
            g -= kutu(x + sx * 4.5 - 1.1, x + sx * 4.5 + 1.1, 85.2, 90.8, ZR - 7, ZR + 1)
    g -= kutu(ax0, ax1, BY1 - D - 1, BY1 + 1, ZT, 0)
    for x, y in vida:
        g -= silz(1.25, ZT + 1, 0, x, y)
    yv = lambda r, x, z, y0, y1: Plane((x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * extrude(Circle(r), y1 - y0)
    for x in pvida:
        g -= yv(1.25, x, -11.7, BY1 - 8, BY1 + 1)
    ekle("kutu_govde", "Kart kutusu", "#2f7fd1", (0, 40, -10), g)

    # Kapak: soketlerin üstü alçak ve pencereli, gerisi yüksek
    yk = KY0 + 14.5
    k = kutu(BX0, BX1, BY0, BY1, ZR, ZR + D)
    k += kutu(IX0 - D, IX1 + D, yk - D, BY1, ZR, ZU) + kutu(KX1 + 3 - D, IX1 + D, BY0, BY1, ZR, ZU)
    k -= kutu(IX0, IX1, yk, BY1 - D, ZR - 1, ZU - D) + kutu(KX1 + 3, IX1, BY0 + D, BY1 - D, ZR - 1, ZU - D)
    for _, q, n in giris:
        k -= kutu(*xh(q, n, .8), ZR - 1, ZR + 4)
    for x in (KX0 + 2, KX1 - 2):                                  # kartı üstten tutan pimler
        k += silz(1.4, ZKU, ZR + 1, x, KY0 + 1.5) + silz(1.4, ZKU, ZU - 1, x, KY1 - 1.5)
    k -= kutu(ax0, ax1, BY1 - D - 1, BY1 + 1, ZR - 1, ZU - D)
    for x, y in vida:
        k -= silz(1.65, ZR - 1, ZR + 4, x, y)
    ekle("kutu_kapak", "Vidalı kapak", "#8fc1ee", (0, 150, 110), k)
    ekle("kutu_vida", "Kapak vidaları (M3)", "#9aa1a9", (0, 150, 145),
         [silz(1.2, ZR - 7, ZR + D, x, y) + silz(2.75, ZR + D, ZR + D + 2, x, y) for x, y in vida])
    p = kutu(BX0 + 1, KX1 + 5.5, BY1 + .02, BY1 + 3, Z0, ZU)
    for x in pvida:
        p -= yv(1.65, x, -11.7, BY1 - 1, BY1 + 4)
    ekle("kutu_panel", "Çıkış paneli (soket seçilince delinecek)", "#ffb347", (0, 215, 0), p)
    ekle("kutu_pvida", "Panel vidaları (M3)", "#9aa1a9", (0, 235, 0),
         [yv(1.2, x, -11.7, BY1 - 6, BY1 + 3) + yv(2.75, x, -11.7, BY1 + 3, BY1 + 5) for x in pvida])
    ekle("kutu_profil", "Kutuyu profile bağlayan M5 vidalar", "#9aa1a9", (0, 40, 40),
         [silz(2.5, -4.9, 5, x, 70.5) + silz(4.5, 5, 9, x, 70.5) + kutu(x - 5, x + 5, 66.3, 74.7, -4.9, -2.1) for x in (-50, 50)])

    # Kart ve parçaları (dizilimden)
    kart = kutu(KX0, KX1, KY0, KY1, ZK, ZKU)
    ekle("filtre", "Filtre kartı (şimdilik 5x7 cm)", "#2aa84a", (0, 40, 26), kart)
    ust = (0, 40, 34)
    for i, (ad, q, n) in enumerate(giris + cikis):
        a = xh(q, n)
        s = kutu(*a, ZKU, ZKU + 7) - kutu(a[0] + .8, a[1] - .8, a[2] + .8, a[3] - .8, ZKU + 1, ZKU + 8)
        ekle(f"soket{i + 1}", ad, "#f4f1e6", ust, s)
    parca = []
    for a, b in (((1, 0), (1, 4)), ((9, 0), (9, 4)), ((17, 0), (17, 4)), ((13, 7), (13, 11)), ((17, 7), (17, 11)), ((5, 11), (9, 11))):
        (x0, y0), (x1, y1) = delik(*a), delik(*b)
        x, y, ux, uy = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) > 1, abs(y1 - y0) > 1
        parca.append(kutu(x - (3.1 if ux else 1.2), x + (3.1 if ux else 1.2), y - (3.1 if uy else 1.2), y + (3.1 if uy else 1.2), ZKU, ZKU + 2.4))
    ekle("direnc", "Dirençler", "#d8b98a", ust, parca)
    parca = []
    for a, b in (((1, 9), (3, 9)), ((9, 13), (7, 13)), ((15, 11), (15, 9)), ((19, 11), (19, 9))):
        (x0, y0), (x1, y1) = delik(*a), delik(*b)
        x, y, w = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) > 1
        parca.append(kutu(x - (2.5 if w else 1.25), x + (2.5 if w else 1.25), y - (1.25 if w else 2.5), y + (1.25 if w else 2.5), ZKU, ZKU + 6))
    ekle("kondansator", "100nF kondansatörler", "#e08a2e", ust, parca)
    (x0, y), (x1, _) = delik(2, 12), delik(3, 12)
    ekle("elektrolitik", "10uF kondansatör", "#26408f", ust, silz(2.5, ZKU, ZKU + 11, (x0 + x1) / 2, y))
    return P


def yay_yap(c, L):
    """Sık ve seyrek sarımlı yay (görünüş fotoğraftan)."""
    h, r, out = L - TEL - .1, (YAY_CAP - TEL) / 2, []
    for z0, boy, tur in ((TEL / 2 + .05, h * .3, 7), (TEL / 2 + .05 + h * .3, h * .7, 8)):
        yol = Pos(0, 0, z0) * Helix(boy / tur, boy, r)
        out.append(sweep(Plane(yol @ 0, z_dir=yol % 0) * Circle(TEL / 2), yol, frame=SweepFrame.FRENET))
    return [Pos(x, 0, 0) * s for x in c["yer"] for s in out]


YAY = dict(k="yay", ad="Amortisör yayı", renk="#f2f2f2", grup="yay", pat=(0, 0, 34))


def yay_boyu(L):
    return L - YAY_ON - YAY_ARKA


def yerlesim(c, aci, d=0, j=YAT0):
    p, r, L, (ay, az), _ = kinematik(c, aci, d)
    on = Location(Plane((0, *p), x_dir=(1, 0, 0), z_dir=(0, ay, az)))
    G = dict(sabit=Location(), kol=Pos(0, *MIL) * Rot(-aci, 0, 0), on=on, pim=Pos(0, *r), yay=on * Pos(0, 0, YAY_ON),
             arka=Location(Plane((0, *r), x_dir=(1, 0, 0), z_dir=(0, -ay, -az))))
    yy, yz, ya = yuz_yeri(aci, j)
    G["yuz"] = Pos(0, MIL[0] + yy, MIL[1] + yz) * Rot(-ya, 0, 0)
    ez = ezilme(c, aci)
    if "tpu" in c:                 # ön yüzü itilir, arkası sabit
        e, q = c["eksen"], c["tpu_yer"]
        G["tpu"] = Location(Plane((0, q[0] + e[0] * ez, q[1] + e[1] * ez), x_dir=(1, 0, 0), z_dir=(0, *e)))
    return G, ez, yay_boyu(L)


def liste(s):
    return s if isinstance(s, list) else [s]


def montaj(c, P, aci, d=0, j=YAT0):
    G, ez, yl = yerlesim(c, aci, d, j)
    out = []
    for q in P:
        ss = liste(q["s"])
        if q["grup"] == "tpu":     # hacmi koruyarak kısalır
            ss = [silz(TPU_R * math.sqrt(TPU_L / (TPU_L - ez)), 0, TPU_L - ez)]
        out.append((q, [G[q["grup"]] * s for s in ss]))
    return out + [(YAY, [G["yay"] * s for s in yay_yap(c, yl)])]


def cakisma(M, hepsi, yalniz=None):
    """Çiftlerin ortak hacmi (mm3). hepsi=False: birlikte duran grupları yeniden denetlemez."""
    kati = [(q, s, s.bounding_box()) for q, ss in M for s in ss]
    kotu, n = [], 0
    for (a, sa, ba), (b, sb, bb) in itertools.combinations(kati, 2):
        if yalniz and yalniz not in (a["k"], b["k"]):
            continue
        if (a["k"] == b["k"] == "yay") or (not hepsi and a["grup"] == b["grup"]):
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
    sbt = [dict(q, s=[Pos(-c["x"], 0, 0) * s for s in liste(q["s"])]) for q in kutu_parcalari()] + P[-1:]
    P = P[:-1] + sbt
    for q in P:
        for s in liste(q["s"]):
            if not (s.is_valid and len(s.solids()) == 1):
                yaz.append(f"UYARI {q['k']} geçersiz ya da {len(s.solids())} parça")
                hata = True
    top = 0
    for d in range(len(c["delik"])):
        for i in range(8):
            aci = BIRAK + c["strok"] * i / 7
            kotu = []
            for j in range(len(YATIS)):       # öbür açı kademelerinde yalnız yüz yer değiştirir
                M = montaj(c, P[:-len(sbt)], aci, d, j) + [(q, q["s"]) for q in sbt]
                kotu += [(YATIS[j]["aci"], *q) for q in cakisma(M, d == 0 and i == 0, None if j == YAT0 else "yuz")[1]]
                top += 1
            if kotu:
                hata = True
                yaz.append(f"delik {d} açı {aci - BIRAK:.1f}: {kotu}")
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
            L = [kinematik(c, BIRAK + c["strok"] * i / 50, d)[2] for i in range(51)]
            print(f"{ad} delik {d}: baş {F[0]:.1f}, tepe {F[m]:.1f} (yolun %{m * 2}), son {F[-1]:.1f} N temsili; "
                  f"sonda tepeye göre %{100 * (1 - F[-1] / F[m]):.0f} düşüş; amortisör {L[0]:.1f}-{min(L):.1f} mm, dibe {min(L) - LB:.1f} mm kala duruyor")
            if min(L) - LB < PAY or max(L) > LA - .5:
                print("SORUN: amortisör sınırı aşılıyor")
                hata = True
        if "tpu" in c:
            print(f"fren TPU ezilmesi {ezilme(c, c['bas']):.1f} mm / {TPU_L:.0f}")

    # STEP + STL + görüntüleyici verisi
    geo, kayit, veri, ust = {}, {}, [], []

    def bilesik(ad, renk, ss, x):
        r = []
        for i, s in enumerate(ss):
            k = Pos(x, 0, 0) * s.solids()[0]
            k.label, k.color = ad + (f" {i + 1}" if len(ss) > 1 else ""), Color(renk)
            r.append(k)
        return r

    def ag(ss, aci=.3):
        v, f = [], []
        for s in ss:
            vs, fs = s.tessellate(.1, aci)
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
        yl0 = yay_boyu(L0)
        for q in P + [dict(YAY, s=yay_yap(c, yl0))]:
            veri.append({k: v for k, v in q.items() if k != "s"} | dict(ped=ad, g=ag(liste(q["s"]), .8 if q["k"] == "yay" else .3)))
        kayit[ad] = dict(c) | dict(yl0=yl0)
    rr = ray()
    ust += bilesik("Alüminyum profil", "#c3c8ce", rr, 0)
    veri.append(dict(k="profil", ad="Alüminyum profil", renk="#c3c8ce", grup="ray", pat=(0, 0, -45), ped="", g=ag(rr)))
    KP = kutu_parcalari()
    ust.append(Compound(label="Kart kutusu", children=[k for q in KP for k in bilesik(q["ad"], q["renk"], liste(q["s"]), 0)]))
    for q in KP:
        veri.append({k: v for k, v in q.items() if k != "s"} | dict(ped="kutu", g=ag(liste(q["s"]))))
    c = Compound(label="Pedal seti kavramı", children=ust)
    export_step(c, os.path.join(BURASI, "pedal_seti.step"))
    export_stl(c, os.path.join(BURASI, "pedal_seti.stl"), tolerance=.1, angular_tolerance=.3)
    sabit = dict(BIRAK=BIRAK, MIL=MIL, TPU_L=TPU_L, TPU_R=TPU_R, ITICI_R=ITICI_R, LA=LA, LB=LB, K_YAY=K_YAY, ON_YUK=ON_YUK, YAY_ON=YAY_ON, YAY_ARKA=YAY_ARKA, YATIS=YATIS, YAT0=YAT0, EK=(KART_X - 36 + 3 + EK_YER / 2, 99 + KART_Y / 2, -17))
    json.dump(dict(sabit=sabit, pedal=kayit, geo=geo, parca=veri), open(os.path.join(BURASI, "parcalar.json"), "w"),
              ensure_ascii=False, separators=(",", ":"))
    sys.exit(hata)
