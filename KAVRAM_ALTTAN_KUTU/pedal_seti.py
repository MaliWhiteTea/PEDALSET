"""Debriyaj + fren + gaz KAVRAM modeli (build123d). Baskıya hazır tasarım değildir.

Çalıştırma:  ~/.local/share/build123d/bin/python pedal_seti.py
Üretir: alttan_kutu.step/.stl (bırakılmış) ve parcalar.json (goruntuleyici_yap.py kullanır).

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
KULAK_IC, KULAK_DIS, KAPAK_DIS = 17.0, 25.0, 30.6
# Baskı payı: vida geçiş yarıçapları (basılan delik daralır) ve geçme boşluğu
V5, V4, V3, GEC = 2.75, 2.25, 1.7, 0.1
KULAK_DIL, KULAK_VIDA = (-68.5, -40.2), (-75.3, -34.5)     # kulağın tabana giren dili ve vidaları (y)
KULAK_TOPUK = -20.5                # basınca yükün bindiği arka uç (y); uzun olması vidaları rahatlatır
KABLO_Y = 16.5                     # kablonun tabana indiği yer, milin arkasında
GAZ_VIDA = (33.5, 43.5)            # gaz yay kulağını kollara bağlayan M4 vidalar
YAY_VIDA = (9.0, 32.0)             # frenin küçük arka yay ayağının vidaları
MIK_R, MIK_D, MIK_H = 28.0, 6.0, 3.0
SENSOR_BOSLUK = 4.0                # mıknatıs yüzü ile sensör arası; 3 mm hesapta (N35 kabulü) sensörü yolun iki ucunda doyuruyor, ölçülmedi
TPU_L, TPU_R, HUCRE_L, ITICI_R = 22.0, 11.5, 10.0, 13.0   # frende TPU boyu, yarıçapı ve yük hücresine ayrılan boşluk

# --- PEDAL YÜZÜ AÇISI: basılmazken yüz dikeyden kaç derece uzağa yatar -------
# Her kademenin yüzün arkasındaki blokta kendi delik çifti var; kolun (0, 58) ve (0, 77) delikleri değişmez.
# L: kademenin alt deliği, bloktaki (v, u - 58) yeri. Üst delik 19 mm yukarıda, kademe açısı kadar yatık.
YATIS = [dict(aci=10, L=(2.5, -2.0)), dict(aci=20, L=(-4.0, -3.0)), dict(aci=30, L=(3.0, 5.0))]
YAT0 = 1                           # varsayılan kademe
YUZ_ARKA, YUZ_KAL = -21.8, 9.0       # yüz levhasının düz arkası (bloktaki v) ve en kalın yeri
YUZ_VIDA = (6.5, 28.0)               # levhayı bloğa bağlayan M4 vidaların yüksekliği

# --- KART KUTUSU -----------------------------------------------------------
KART_X, KART_Y, KART_K = 70.0, 50.0, 1.6    # delikli kart; boyu değişirse kutu buna göre büyür
KART_SUTUN, KART_SATIR = 24, 18             # delik sayısı (2,54 aralık)
# Çıkış soketi (Motorobit KOM.KNN.13.000044): gövde ölçüsü üreticinin çizimi, YERİ HESAP; gerçek parça ölçülmedi
RJ_G, RJ_Y, RJ_D = 16.26, 13.1, 15.75
RJ_X, RJ_TASMA, RJ_UST = -3.81, .8, 17.0    # kart ortasına göre x, kart kenarından taşma, kart üstünden tepe yüksekliği
# Kablo kanalı: sensör başına üç adet 24 AWG tel. Mali telin dışını 1,2-1,3 ölçtü; teller birbirine sarılı geçebilir.
KANAL_G, KANAL_D, TEL_DIS = 6.0, 5.0, 1.3
DEMET_R = TEL_DIS / 2 * (1 + 2 / math.sqrt(3))       # sarılı üç telin çevrel yarıçapı: 1,4
DEMET_PAY = 0.2                    # denetimde yarıçapa eklenen pay (gevşek sarım)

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
YAY_RENK = "#7a52b3"               # yaya göre yeniden basılacak küçük parçaların ortak rengi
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


SOMUN = {2.5: (8.0, 4.7), 2: (7.0, 3.2), 1.5: (5.5, 2.4)}      # vida yarıçapı: somunun anahtar ağzı ve kalınlığı (ISO 4032)
PROFIL_OTURMA, BAS_Z = 20.1, 3.2   # M5x25 profil vidasının ve alttan M4x20 kulak vidasının oturduğu yükseklik (Mali'nin elindeki yıldız mercimek başlılar)


def bas_yuvasi(x, y):
    """Tabanın altından M4 mercimek baş yuvası. Tavanı iki adımda daralır ki desteksiz köprü kurulabilsin."""
    d = silz(4.2, BAS_Z - .01, 9, x, y)
    return silz(V4, -1, 9, x, y) + silz(4.2, -1, BAS_Z, x, y) + (d & kutu(x - V4, x + V4, y - 5, y + 5, BAS_Z - .01, BAS_Z + .2)) + kutu(x - V4, x + V4, y - V4, y + V4, BAS_Z, BAS_Z + .4)


KOL_BAS, KOL_SOMUN = 2.6, 3.5      # koldaki gömme yuvaların derinliği: sağda bombe başlı M4x30 (ISO 7380), solda M4 somun


def altigen(ag, x0, x1, y, z):
    """x boyunca altıgen; ag: anahtar ağzı, köşeleri yukarı ve aşağı bakar."""
    return Plane((x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(RegularPolygon(ag / 2, 6, major_radius=False, rotation=90), x1 - x0)


def vida_x(r, x0, x1, y, z, bas_r, bas_h):
    somun = altigen(SOMUN[r][0], x0 - SOMUN[r][1], x0, y, z)
    return silx(r, x0, x1, y, z) + silx(bas_r, x1, x1 + bas_h, y, z) + somun


def boru(yol, r=None):
    """Kablonun gittiği yol, sarılı üç tel kalınlığında."""
    r = r or DEMET_R
    s = None
    for a, b in zip(yol, yol[1:]):
        d = Vector(*b) - Vector(*a)
        k = Plane(a, z_dir=d) * extrude(Circle(r), d.length) + Pos(*b) * Sphere(r)
        s = k if s is None else s + k
    return s


def yay_disi(x):
    """Kolun dışındaki yay kulağının yan yüzleri (x > 0 sağ)."""
    a, b = KOL_DIS, YAN - 1.95
    return (a, b) if x > 0 else (-b, -a)


def kol_sekli(c):
    return Sketch() + sar(daire(11, 0, 0), daire(9, 0, 76))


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
    arka = bul(lambda q: (25 * q, 18))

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
    fren = ped == "fren"
    t = Sketch() + RectangleRounded(80, 155, 6) + [Pos(0, s * 70.5) * RectangleRounded(81, 14, 6.9) for s in (-1, 1)]
    t += Pos(0, -75.6) * RectangleRounded(86, 11.2, 2)          # ön kulak vidasının çevresinde et kalsın
    t = extrude(t, TABAN_K)
    # Yan kirişler: tam frende tabanın kulak ile destek arasında bükülmesini önler
    kz = 26 if fren else 18
    yan = yan_levha(make_face(Polyline((-80.5, 0), (78, 0), (78, 14), (62, 14), (76 - kz, kz), (kz - 76, kz), (-62, 14), (-80.5, 14), close=True)), 34.8, 43)
    for q in (-1, 1):
        yan += kutu(26.6, 36, *((62, 78) if q > 0 else (-80.5, -62)), 0, 14)
    t += [yan, mirror(yan, Plane.YZ)]
    for sx in (-1, 1):             # profil vidalarının kuleleri: eldeki M5x25 bunların üstüne oturur
        for s in (-1, 1):
            t += silz(7.5, 0, PROFIL_OTURMA, sx * 33.5, s * 70.5) & kutu(*sorted((sx * 26.3, sx * 43)), -90, 90, -1, 30)
    if fren:                       # ön destek vidalarının çekişini iki kirişe dağıtan enine kiriş
        t += yan_levha(make_face(Polyline((-20, 0), (-9.4, 0), (-9.4, 8.6), (-15.5, 16), (-20, 16), close=True)), -36, 36)
    for s in (-1, 1):
        for sx in (-1, 1):
            t -= silz(V5, -1, 30, sx * 33.5, s * 70.5) + silz(5.4, PROFIL_OTURMA, 30, sx * 33.5, s * 70.5)
            # Kulağın dili üstten girer; kulağı alttan iki M4x20 vida çeker
            t -= kutu(sx * 21 - 4.2, sx * 21 + 4.2, *(q + s_ * .15 for q, s_ in zip(KULAK_DIL, (-1, 1))), -1, 9)
            for q in KULAK_VIDA:
                t -= bas_yuvasi(sx * 21, q)
            for q in ay_vida:
                if fren and q == 0:  # alttan gömme başlı, boydan boya geçen vida
                    t -= silz(V4, -1, 9, sx * 21, q) + Pos(sx * 21, q, 1.2) * Cone(4.3, V4, 2.4)
                else:
                    t -= silz(1.65, -1, 9, sx * 21, q)
    for q in YAY_VIDA if fren else ():
        t -= silz(1.65, -1, 9, -21, q)
    # Kablo kanalı tabanın altında: sağ kulağın içinden gelir, ortadan arka kenara gider
    yk = y0 + KABLO_Y
    t -= Pos(0, 0, -1) * extrude(trace(Polyline((18, yk), (0, yk), (0, 79)), KANAL_G), KANAL_D + 1)
    for i, q in enumerate((-31, -15, 8, 38)):                    # kabloyu tutan tırnaklar; yanlarından 3,4 mm'lik demet girer
        t += kutu(-3.5, -.4, q - 3, q + 3, 0, 1.3) if i % 2 else kutu(.4, 3.5, q - 3, q + 3, 0, 1.3)
    ekle("taban", "Taban (kablo kanalı altında)", "#3b4048", "sabit", (0, 0, -18), t)

    # Kulaklar
    orta = rad((BIRAK + c["bas"]) / 2)
    sy, sz = y0 + MIK_R * math.sin(orta), MIL[1] + MIK_R * math.cos(orta)
    day = [(y0 + a, MIL[1] + b) for a, b in dayama_yerleri(c)]
    ust = Sketch() + sar(daire(13, *MIL), daire(11, sy, sz), *[daire(7.5, *q) for q in day])
    # Sensör kablosunun kulaktaki yolu: mil yatağı ile arka dayama cıvatasının arasından tabana iner
    km = math.dist(MIL, day[1])
    kq = (8.1 + km - V5) / 2 / km
    orta_ = tuple(a + (b - a) * kq for a, b in zip(MIL, day[1]))
    kyol = [(sy + 1, sz - 2), (sy + 1, sz - 11), orta_, (y0 + KABLO_Y, 9), (y0 + KABLO_Y, -1)]
    ayak = Sketch() + (sar(dikd(-80.5, -29.5, TABAN_K, 23), dikd(-80.5, KULAK_TOPUK, TABAN_K, 15), daire(13, *MIL)) & dikd(-90, 0, TABAN_K, 90)) + dikd(*KULAK_DIL, .3, 9)
    ayak += sar(daire(7.5, *day[1]), dikd(-46, -31, 17, 22))      # basma dayamasının altında keskin iç köşe kalmasın
    for sx, k, ad in ((-1, "kulak_sol", "Sol kulak"), (1, "kulak_sag", "Sağ kulak (sensörlü)")):
        x0, x1 = (KULAK_IC, KULAK_DIS) if sx > 0 else (-KULAK_DIS, -KULAK_IC)
        dis = ust + ayak + trace(Polyline(*kyol[:4]), KANAL_G + 5) if sx > 0 else ust + ayak      # kanalın iki yanında dolgu kalsın
        s = yan_levha(dis, x0, x1) - silx(6.8, x0 - 1, x1 + 1, *MIL)
        # Burç yuvası içeriden açılır: dışta 45 derecelik omuz, içte kol burcu tutar; mile bilezik gerekmez
        omuz = silx(8 + GEC, 16, 22.2, *MIL) + Plane((22.2, *MIL), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(Circle(8 + GEC), 1.2 + GEC, taper=45)
        s -= omuz if sx > 0 else mirror(omuz, Plane.YZ)
        for q in day:
            s -= silx(V5, x0 - 1, x1 + 1, *q)
        if sx > 0:
            # Kör yuva: sensörün yüzü dibe dayanır, mıknatısa uzaklık lehime bağlı kalmaz
            s -= kutu(KOL_DIS + SENSOR_BOSLUK, 26, sy - 3.5, sy + 3.5, sz - 5, sz + 2)
        if sx > 0:                 # sensör kablosunun kanalı, dibinde içeriye geçer
            s -= yan_levha(trace(Polyline(*kyol), KANAL_G - .5), KULAK_DIS - 4.5, 26)
            s -= kutu(16, 26, y0 + KABLO_Y - KANAL_G / 2, y0 + KABLO_Y + KANAL_G / 2, -1, KANAL_D)
        for q in KULAK_VIDA:       # dik vida yolu ve yandan sokulan M4 somunun penceresi
            s -= silz(V4, 7, BAS_Z + 20.3, sx * 21, q) + kutu(sx * 21 - 5, sx * 21 + 5, q - 3.6, q + 3.6, 13, 16.5)
        ekle(k, ad, "#2f7fd1", "sabit", (sx * 42, 0, 0), s)
        ekle("vida_" + k, "Kulak vidaları (M4x20) ve somunları", "#9aa1a9", "sabit", (sx * 42, 0, -30),
             [silz(2, BAS_Z, BAS_Z + 20, sx * 21, q) + silz(4, BAS_Z - 3.1, BAS_Z, sx * 21, q) + Pos(sx * 21, q, 13.05) * Rot(0, 0, 0) * extrude(RegularPolygon(3.5, 6, major_radius=False, rotation=0), 3.2) for q in KULAK_VIDA])
        bx = 17.1 if sx > 0 else -22.1
        rul = silx(8, bx, bx + 5, *MIL) - silx(4 if fren else 4.15, bx - 1, bx + 6, *MIL)      # burçta mil döner: 0,3 mm boşluk
        if fren:
            for q in (bx - .01, bx + 4.51):
                rul -= silx(6.8, q, q + .5, *MIL) - silx(5.2, q, q + .5, *MIL)
        ekle("yatak_" + k[6:], "688ZZ rulman (8x16x5)" if fren else "Basılmış burç (8x16x5)", "#e8c33a" if fren else "#f0e2c4",
             "sabit", (sx * 62, 0, 0), rul)
    for q, k, ad, pat in ((day[0], "dayama_on", "Bırakma dayaması", (0, -45, 20)), (day[1], "dayama_arka", "Basma dayaması", (0, 34, 14))):
        ekle(k, ad, "#4a5058", "sabit", pat, silx(4, -16.9, 16.9, *q) - silx(V5, -17, 17, *q))
        ekle("civata_" + k[7:], "Dayama cıvatası (M5)", "#9aa1a9", "sabit", (90, *pat[1:]),
             vida_x(2.5, -KULAK_DIS, KAPAK_DIS if k == "dayama_arka" else KULAK_DIS, *q, 4.25, 5))

    ekle("mil", "Mil (hazır 8x50 mm silindirik pim)", "#eef1f4", "kol", (0, -38, -14), silx(4, -KULAK_DIS, KULAK_DIS))

    # Kollar
    kg = kol_sekli(c)
    yari = rad(c["strok"] / 2)
    for sx, k, ad in ((-1, "kol_sol", "Sol kol"), (1, "kol_sag", "Sağ kol (mıknatıslı)")):
        x0, x1 = (KOL_IC, KOL_DIS) if sx > 0 else (-KOL_DIS, -KOL_IC)
        s = yan_levha(kg, x0, x1) - silx(4 + GEC, x0 - 1, x1 + 1)
        for u in (58, 77):
            s -= silx(V4, x0 - 1, x1 + 1, 0, u)
        for u in ((c["itU"],) if fren else GAZ_VIDA if ped == "gaz" else ()):       # iticinin / gaz yay kulağının gömme vidaları
            s -= silx(V4, x0 - 1, x1 + 1, 0, u)
            s -= silx(4.0, KOL_DIS - KOL_BAS, 17, 0, u) if sx > 0 else altigen(7.3, -17, KOL_SOMUN - KOL_DIS, 0, u)
        s -= Plane((sx * 12.5, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(Circle(1.25), 14)
        if sx > 0:
            yv = [(MIK_R * math.sin(q * yari), MIK_R * math.cos(q * yari)) for q in (-1, 1)]
            for q in yv:
                s -= silx(MIK_D / 2 + GEC, x1 - MIK_H - .15, x1 + 1, *q)
            if math.dist(*yv) < MIK_D + 1.6:      # araları çok ince kalacaksa iki mıknatıs tek yuvaya girer
                s -= yan_levha(Sketch() + sar(*[daire(MIK_D / 2 + GEC, *q) for q in yv]), x1 - MIK_H - .15, x1 + 1)
        ekle(k, ad, "#d8344f", "kol", (sx * 22, -30, 12), s)
    ekle("setskur", "Setskur (kolu mile kilitler)", "#6c737b", "kol", (0, -62, 12),
         [Plane((sx * 12.5, -4, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(Circle(1.25), 6) for sx in (-1, 1)])
    # Bırakılmışken arkadaki (S) mıknatıs sensörün önünde: gerilim yüksek. Basınca N gelir: gerilim düşer.
    for q, k, renk, ad in ((1, "miknatis_s", "#7d5cff", "Mıknatıs (S yüzü dışa)"), (-1, "miknatis_n", "#ff3b30", "Mıknatıs (N yüzü dışa)")):
        ekle(k, ad, renk, "kol", (33, -30, 12), silx(MIK_D / 2, KOL_DIS - MIK_H, KOL_DIS, MIK_R * math.sin(q * yari), MIK_R * math.cos(q * yari)))

    # Pedal yüzü
    g, h = c["yuz"]
    R, um, on = h * h / 36, h / 2 - 12, YUZ_ARKA - YUZ_KAL      # blok ekseni: başlangıç koldaki (0, 58) deliği hizası
    levha = Plane((0, YUZ_ARKA, um), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(RectangleRounded(g, h, 7), YUZ_KAL)
    levha = levha & yan_levha(daire(R, on + R, um), -g / 2, g / 2)
    yv = lambda rr, a, b, z: Plane((0, a, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * extrude(Circle(rr), b - a)
    vb = YUZ_ARKA - 4.2                                          # vida başının oturduğu yer
    for q in YUZ_VIDA:
        levha -= yv(V4, on - 1, 0, q) + yv(4.4, on - 1, vb, q)
    ekle("yuz", "Pedal yüzü", "#23262b", "yuz", (0, -85, 28), levha)
    ekle("yuz_vida", "Yüz vidaları (M4x20) ve somunları", "#9aa1a9", "yuz", (0, -112, 28),
         [yv(2, vb, vb + 20, q) + yv(4, vb - 3.1, vb, q) + kutu(-3.5, 3.5, YUZ_ARKA + 7.5, YUZ_ARKA + 10.7, q - 3.5, q + 3.5) for q in YUZ_VIDA])
    dlk = []
    for q in YATIS:
        dv, du = don((0, 19), BIRAK - q["aci"])
        dlk += [q["L"], (q["L"][0] + dv, q["L"][1] + du)]
    yuz = yan_levha(Sketch() + sar(*[daire(4.5, *q) for q in dlk], dikd(YUZ_ARKA, YUZ_ARKA + 12, 0, 33)), -8.4, 8.4)
    for q in YUZ_VIDA:             # vida yolu ve yandan sokulan somunun yuvası
        yuz -= yv(V4, YUZ_ARKA - 1, YUZ_ARKA + 16.3, q) + kutu(-3.7, 9, YUZ_ARKA + 7.4, YUZ_ARKA + 10.9, q - 3.6, q + 3.6)
    for q in dlk:
        yuz -= silx(V4, -10, 10, *q)
    if fren:                       # her kademede iticinin geçtiği yer
        for q in YATIS:
            # iticiye 0,3 mm boşluk
            iz = kutu(-10, 10, -5.3, c["itV"] - 3, c["itU"] - 6, c["itU"] + 5) + kutu(-14, 14, c["itV"] - 5.3, c["itV"] + .5, c["itU"], c["itU"] + ITICI_R + .3)
            yuz -= Pos(0, *q["L"]) * Rot(q["aci"] - BIRAK, 0, 0) * Pos(0, 0, -58) * iz
    ekle("aci_blok", "Açı bloğu (3 kademe)", "#1d9a8a", "yuz", (0, -62, 28), yuz)
    ekle("vida_yuz", "Pedal yüzü vidaları (M4)", "#9aa1a9", "kol", (72, -45, 24),
         [vida_x(2, yay_disi(-1)[0] if -YAN in c["yer"] else -KOL_DIS, yay_disi(1)[1] if YAN in c["yer"] else KOL_DIS, 0, u, 3.5, 4) for u in (58, 77)])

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

    # Yayın öndeki kulakları: yay değişirse yalnız bunlar ve arka ayak yeniden basılır
    v, u = c["P"]
    if c["yer"] == (0,):           # iki kolun arasında: tek çatal, pim iki kulağın kör deliklerinde hapis
        for x, k in ((-1, "sol"), (1, "sag")):                    # iki yarım, ortada birleşir
            b = [daire(5.2, 0, q) for q in GAZ_VIDA]
            ince = Sketch() + sar(*b, daire(4.9, v, u))
            s = yan_levha(ince, 2.1, 8.4) + yan_levha((Sketch() + sar(*b)) + (ince & dikd(-9, v - 5.8, 0, 90)), .05, 2.2)
            for q in GAZ_VIDA:
                s -= silx(V4, -1, 9, 0, q)
            s -= silx(V5 - .1, -1, 7.75, v, u)      # kör delik: kol pimin yalnız kenarını örtüyor, pimi bu dip tutar
            ekle("on_kulak_" + k, "Yay kulağı", YAY_RENK, "kol", (x * 8, 40, 0), s if x > 0 else mirror(s, Plane.YZ))
        ekle("vida_kulak", "Yay kulağı vidaları (M4, gömme)", "#9aa1a9", "kol", (60, 0, 4), [vida_x(2, KOL_SOMUN - KOL_DIS, KOL_DIS - KOL_BAS, 0, q, 3.8, 2.2) for q in GAZ_VIDA])
        ekle("pim_on", "Amortisörün ön pimi (hazır 5x15 mm silindirik pim)", "#9aa1a9", "kol", (40, 40, 0), silx(2.5, -7.5, 7.5, v, u))
    else:                          # kolun dışında: pedal yüzünün iki vidasıyla tutulan düz levha
        ps = []
        for x in c["yer"]:
            x0, x1 = yay_disi(x)
            s = yan_levha(Sketch() + sar(daire(6.5, 0, 58), daire(6.5, 0, 77)) + sar(daire(6.5, 0, 59), daire(6.5, 0, 69), daire(4.9, v, u)), x0, x1)
            for q in (58, 77):
                s -= silx(V4, x0 - 1, x1 + 1, 0, q)
            s -= silx(V5, x0 - 1, x1 + 1, v, u)
            ekle("on_kulak_" + ("sag" if x > 0 else "sol"), "Yay kulağı", YAY_RENK, "kol", (52 if x > 0 else -52, 0, 0), s)
            # Eldeki M5x25: baş içeride, somun dışarıda (ucu içeri bakarsa açı bloğuna değer)
            q = silx(4.75, KOL_DIS - 3.7, KOL_DIS, v, u) + silx(2.5, KOL_DIS, KOL_DIS + 25, v, u) + altigen(8, YAN + 1.9, YAN + 6.6, v, u)
            ps.append(q if x > 0 else mirror(q, Plane.YZ))
        ekle("pim_on", "Amortisörün ön cıvatası (M5x25)", "#9aa1a9", "kol", (84 if len(ps) > 1 else -84, 10, 22), ps)

    # Arka pim (M3)
    if c["yer"] == (0,):
        a, b, ara = -KOL_DIS, KOL_DIS, [(2.85, KOL_IC), (-KOL_IC, -2.85)]
    elif n > 1:
        a, b, ara = -YAN - 2.85, YAN + 2.85, [(-YAN + 2.85, -KOL_DIS), (KOL_DIS, YAN - 2.85)]
    if fren:
        x1 = -YAN + 2.85           # yay ayağının dış yüzü; somunu kuleye bakan yüzünde
        ekle("pim_arka", "Amortisörün arka vidası (M3)", "#9aa1a9", "pim", (-70, 40, 0),
             silx(1.5, -YAN - 2.85, -16.8) + silx(2.75, -YAN - 5.25, -YAN - 2.85) + Plane((-19.2, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(RegularPolygon(3.18, 6), 2.4))
    else:
        ekle("pim_arka", "Amortisörün arka vidası (M3)", "#9aa1a9", "pim", (70, 40, 0), vida_x(1.5, a, b, 0, 0, 2.75, 3))
        ekle("ara_arka", "Ara parçası (baskı)", YAY_RENK, "pim", (32, 40, 0), [silx(3.5, p, q) - silx(V3, p - 1, q + 1) for p, q in ara])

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
        # TPU ve hücre üstten konur: üstü açık yatak, altı tabana kadar dolu (desteksiz basılır)
        f = c["s0"] + TPU_L - 8
        kule += make_face(Polyline(nokta(f, 9), nokta(f, -16.5), (ay0 + 2, TABAN_K + 1), (ay0 + 40, TABAN_K + 1), nokta(arka_s + 3, 9), close=True))
        ds += yan_levha(kule, -KOL_DIS, KOL_DIS)
        ds += kutu(-26, 26, ay0, 4.2, 11, 24)                      # tam frende yukarı çekilen ön vidaların altı kalın
        ds -= TP * (silz(14.2, -1, TPU_L + HUCRE_L) + kutu(-14.2, 14.2, -40, 0, -1, TPU_L + HUCRE_L))
        ekle("hucre", "Yük hücresi yeri (şimdilik dolgu)", "#b9e34b", "sabit", (0, -14, 46), TP * silz(12.5, TPU_L, TPU_L + HUCRE_L))
        ekle("tpu", "TPU baskı parça", "#ff9500", "tpu", (0, -30, 62), silz(TPU_R, 0, TPU_L))
        it = Plane((0, c["itV"] - 5, c["itU"]), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * extrude(Circle(ITICI_R), 5)
        it += kutu(-8.4, 8.4, -5, c["itV"] - 4, c["itU"] - 5.5, c["itU"] + 4.7)
        ekle("itici", "Fren iticisi (TPU'ya basar)", "#15756a", "kol", (0, 30, 4), it - silx(V4, -10, 10, 0, c["itU"]))
        ekle("vida_itici", "İtici vidası (M4, gömme)", "#9aa1a9", "kol", (60, 0, 4), vida_x(2, KOL_SOMUN - KOL_DIS, KOL_DIS - KOL_BAS, 0, c["itU"], 3.8, 2.2))
    else:
        prof = Sketch() + sar(dikd(ay0 + 3, ay1 - 3, TABAN_K, 13), *[daire(6.5, *q) for q in D])
        for x0, x1 in ((8.5, 16.5), (-16.5, -8.5)):
            ds += yan_levha(prof, x0, x1)
        if ped == "debriyaj":      # iki yanağı bağlayan perde
            ds += kutu(-8.5, 8.5, D[-1][0] - 5, D[-1][0] + 5, 11, D[-1][1])
    for q in () if fren else D:
        ds -= silx(V3, -20, 20, *q)
    for sx in (-1, 1):
        for q in ay_vida:
            ds -= silz(V4, 5, 25, sx * 21, q)
    if fren:
        for q in YAY_VIDA:
            ds -= silz(V4, 5, 14, -21, q)
        ekle("tpu_destek", "TPU desteği", "#2f7fd1", "sabit", (0, 60, 0), ds)
        # Yayın küçük ayağı: TPU desteğinin kenarına iki vidayla oturur
        x0, x1 = -YAN + 2.95, -16.7
        ya = kutu(-26, x1, YAY_VIDA[0] - 4.6, YAY_VIDA[1] + 4.6, 12, 16)
        ya += yan_levha(Sketch() + sar(dikd(YAY_VIDA[0] + 4.4, YAY_VIDA[1] - 4.4, 15, 17), daire(6, *D[0])), x0, x1)
        ya -= silx(V3, -30, -10, *D[0]) + Plane((x1 - 2.6, *D[0]), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(RegularPolygon(3.3, 6), 4)
        for q in YAY_VIDA:
            ya -= silz(V4, 5, 20, -21, q)
        ekle("arka_destek", "Arka yay ayağı", YAY_RENK, "sabit", (-46, 40, 10), ya)
        ekle("vida_ayak", "Yay ayağı vidaları (M4)", "#9aa1a9", "sabit", (-46, 40, 44), [silz(1.65, 1, 16, -21, q) + silz(3.5, 16, 19, -21, q) for q in YAY_VIDA])
    else:
        ekle("arka_destek", "Arka yay ayağı" + (" (3 delikli)" if len(D) > 1 else ""), YAY_RENK, "sabit", (0, 60, 0), ds)
    ekle("vida_destek", "Destek vidaları (M4)", "#9aa1a9", "sabit", (0, 60, 32),
         [silz(2, .1, 30, sx * 21, q) + Pos(sx * 21, q, 1.25) * Cone(4, 2, 2.3) + Pos(sx * 21, q, 24) * extrude(RegularPolygon(3.5, 6, major_radius=False), 3.2)
          if fren and q == 0 else silz(1.65, 1, 12, sx * 21, q) + silz(3.5, 12, 15, sx * 21, q) for sx in (-1, 1) for q in ay_vida])
    ekle("vida_profil", "Profil vidaları (M5x25) ve T somun", "#9aa1a9", "sabit", (0, 0, 40),
         [silz(2.5, PROFIL_OTURMA - 25, PROFIL_OTURMA, a * 33.5, b * 70.5) + silz(4.75, PROFIL_OTURMA, PROFIL_OTURMA + 3.7, a * 33.5, b * 70.5)
          + kutu(a * 33.5 - 5, a * 33.5 + 5, b * 70.5 - 4.2, b * 70.5 + 4.2, -4.9, -2.1) for a in (-1, 1) for b in (-1, 1)])

    # Sensör
    x0 = KOL_DIS + SENSOR_BOSLUK
    ekle("sensor", "SS49E hall sensörü (sabit)", "#111111", "sabit", (52, 0, 30), kutu(x0, x0 + 1.5, sy - 2, sy + 2, sz - 1.5, sz + 1.5))
    ekle("bacak", "Sensör bacakları", "#d9b44a", "sabit", (56, 0, 30),
         [boru([(x0 + .75, sy + q, sz - 1.5), (x0 + .75, sy + q, sz - 2.4), (x0 + 1.75, sy + 2 * q, sz - 3.39), (27.2, sy + 2 * q, sz - 3.39)], .25) for q in (-1.27, 0, 1.27)])
    kz = 3.15
    ekle("kablo", "Sensör kablosu (üç tel sarılı)", "#ff9f1a", "sabit", (74, 0, 0),
         [boru([(27.35, sy + q, sz - 5.93), (27.35, sy + 1 + q / 3, sz - 8.8)], TEL_DIS / 2) for q in (-2.54, 0, 2.54)] + [boru([(27.35, sy + 1, sz - 8.8), (23, *kyol[1]), (23, *kyol[2]), (23, *kyol[3]), (23, kyol[3][0], kz), (0, kyol[3][0], kz), (0, CIKIS[ped], kz)])])
    # Sensör kapağı: kartı ve kulaktaki kanalı örter, arka dayama cıvatasıyla tutulur
    kd = Sketch() + RectangleRounded(20, 25, 2).locate(Location((sy, sz - 2.5))) + trace(Polyline(*kyol[:4], (kyol[3][0], 8.2)), 9.5) + daire(6.5, *day[1])
    kd = kd - daire(6.7, *MIL) - daire(4.6, *day[0]) - dikd(y0 - 40, y0 + 60, -10, 8.2)
    kp = yan_levha(kd, KULAK_DIS, KAPAK_DIS) - silx(V5, 20, 40, *day[1])
    # Kartın yuvası; iki yandaki basamak kartı kulağa bastırır, alttaki iki köşe aşağı kaymasını önler
    kp -= kutu(24, 26.8, sy - 7, sy + 7, sz - 7.7, sz + 8.5) + kutu(24, 29.1, sy - 4.7, sy + 4.7, sz - 12.6, sz + 8.5)
    ekle("sensor_kapak", "Sensör ve kablo kapağı", "#2f7fd1", "sabit", (76, 0, 30), kp)
    ekle("kart", "Sensör kartı (delikli kart, 5x6 delik)", "#2aa84a", "sabit", (62, 0, 30), kutu(25, 26.6, sy - 6.35, sy + 6.35, sz - 7.2, sz + 8.04)
         - [silx(.5, 24, 28, sy + 2.54 * i, sz + 6.77 - 2.54 * j) for i in range(-2, 3) for j in range(6)])
    return P


MANDAL = (149.8, 70.5)
DURDUR = (149.8, -70.5)


def yv_(r, x, z, y0, y1):
    return Plane((x, y0, z), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * extrude(Circle(r), y1 - y0)


def ayak_yap(x, y):
    s = Pos(x, y, ZEMIN) * extrude(RectangleRounded(36, 20, 4), AYAK_H)
    return s - silz(V5, ZEMIN - 1, -19, x, y) - silz(5.2, ZEMIN - 1, ZEMIN + 5, x, y)


# Çekmece ölçüleri (z: tabanların altı 0). Kutu iki profilin arasında, dilleri profillerin iç yuvasında kayar.
AYAK_H = 10.0                               # profillerin altındaki TPU ayak: kutu ile yer arasındaki payı verir
ZEMIN = -20 - AYAK_H
CX0, CX1 = 34.0, 154.0                      # kapalıyken çekmecenin iki ucu
CEK_YOL = 60.0                              # soketlere ulaşmak için çekme yolu
CIKIS = dict(debriyaj=54.0, fren=54.0, gaz=-8.0)      # kablonun taban kanalından aşağı indiği y
# Kablonun çekmeceyle açılıp kapanan U halkası. xf: sabit uç, xm: çekmecedeki bağ, xa: dönüş merkezi (hepsi kapalıyken)
HALKA = dict(debriyaj=dict(xf=30, yf=55, xm=44, ym=23, xa=80, R=16, yon=1), fren=dict(xf=30, yf=51, xm=44, ym=27, xa=80, R=12, yon=1),
             gaz=dict(xf=100, yf=-8, xm=95, ym=-36, xa=58, R=14, yon=-1))
ZKABLO, KABLO_IN = -17.0, 6.9               # U'nun üst kolunun yüksekliği ve alt kola inişi


def kablo_yolu(ad, t=0.0):
    """Taban kanalından karttaki sokete kablo yolu; t: çekmecenin açılması. JS'de aynısı var."""
    h, x = HALKA[ad], PEDAL[ad]["x"]
    y0, xa, xm = CIKIS[ad], h["xa"] + t / 2, h["xm"] + t
    yol = [(x, y0, -.5)] + ([(x, h["yf"], ZKABLO), (h["xf"], h["yf"], ZKABLO)] if ad != "gaz" else [(x - 3, y0, ZKABLO)])
    for i in range(9):
        a = math.pi * i / 8
        yol.append((xa + h["yon"] * h["R"] * math.sin(a), (h["yf"] + h["ym"]) / 2 + h["R"] * math.cos(a), ZKABLO - KABLO_IN * i / 8))
    sy = dict(gaz=-16.51, fren=3.81, debriyaj=24.13)[ad]
    zt = ZKABLO - KABLO_IN
    yol.append((xm, h["ym"], zt))
    if ad != "gaz":
        ya, xg = (16, xm - 1.5) if ad == "debriyaj" else (12, xm - 5)      # iç içe dönerler
        yol += [(xg, h["ym"], zt), (xg, ya, zt), (93 + t, ya, zt)]
    yol += [(97.8 + t, sy, -17.3), (107.9 + t, sy, -7), (107.9 + t, sy, -11.6)]
    return [q for i, q in enumerate(yol) if not i or math.dist(q, yol[i - 1]) > .05]


def kutu_parcalari():
    """Pedalların altındaki çekmeceli kutu. Yerel eksende kurulur (y: dışarı), sonra sağa çevrilir."""
    P = []
    dondur = Rot(0, 0, -90)                 # yerel (x, y) -> dünya (y, -x)

    def ekle(k, ad, renk, pat, s, grup="cekmece"):
        if grup == "cekmece":
            s = [dondur * q for q in s] if isinstance(s, list) else dondur * s
            pat = (pat[1], -pat[0], pat[2])
        P.append(dict(k=k, ad=ad, renk=renk, grup=grup, pat=pat, s=s))

    KX0, KX1, KY1 = -KART_X / 2, KART_X / 2, CX1 - 4.6
    KY0 = KY1 - KART_Y
    W, D = 60.1, 2.0                                              # dış yarı genişlik (profilin iç yüzü 60,5), duvar
    Z0, ZT, ZK, ZU, UST = -27.4, -25.6, -23.0, -4.1, -2.5         # alt, iç taban, kart altı, kapak altı, kapak üstü
    ZKU, KAP = ZK + KART_K, 103.0                                 # kart üstü, kapağın başı

    def delik(sutun, satir):
        """Karttaki deliğin yeri: 0. satır içeri, 0. sütun yerel +x tarafına bakar."""
        return (KX1 - (KART_X - (KART_SUTUN - 1) * 2.54) / 2 - sutun * 2.54,
                KY0 + (KART_Y - (KART_SATIR - 1) * 2.54) / 2 + satir * 2.54)

    giris = [("Gaz girişi (J1)", (4, 2), 3), ("Fren girişi (J2)", (12, 2), 3), ("Debriyaj girişi (J3)", (20, 2), 3)]
    avida = [(x * (W - 6), y) for x in (-1, 1) for y in (KAP + 5, CX1 - 6)]
    kvida = [(x, y) for x in (KX0 - 1.9, KX1 + 1.9) for y in (KY0 + 2.5, KY1 - 2.5)]
    PX0, PX1, PY0, PY1 = RJ_X - 21, RJ_X + 21, KY1 + .15, CX1 - D - .15      # soket paneli

    dis = Pos(0, (CX0 + CX1) / 2) * RectangleRounded(2 * W, CX1 - CX0, 3)
    g = Pos(0, 0, Z0) * extrude(dis, ZU - Z0) - kutu(-W + D, W - D, CX0 + D, CX1 - D, ZT, 9)
    g -= kutu(-W + D, W - D, CX0 - 1, CX0 + D + 1, -20.4, 9)      # arka uç alçak: kablolar üstünden girer
    g -= kutu(4, 46, CX0 - 1, CX0 + D + 1, ZT, 9)                 # gaz halkası çekmece açılınca buradan geriye taşar
    dil = make_face(Polyline((W - 1, -13.6), (W + 2.3, -10.3), (W + 2.3, -7.2), (W - 1, -7.2), close=True))
    dil = Plane((0, CX1 - 3, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(dil, CX1 - CX0 - 6)
    g += dil                                                      # profil yuvasında kayan diller; altı 45 derece
    g += mirror(dil, Plane.YZ)
    # Dilin üstündeki diş, çekme yolunun sonunda durdurucuya dayanır (yerel +x = ön profil)
    g += Plane((0, 87.8, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(
        make_face(Polyline((W - 1, -13.6), (W + 4.1, -8.5), (W + 4.1, -7.2), (W - 1, -7.2), close=True)), 9)
    for x, y in avida:
        a = 1 if x > 0 else -1
        g += kutu(min(x - a * 3.6, a * (W - 1)), max(x - a * 3.6, a * (W - 1)), y - 3.6, min(y + 3.6, CX1 - 1), ZT - 1, ZU)
    for x, y in kvida:
        a = 1 if x > 0 else -1
        g += kutu(min(x - a * 4.5, x + a * 3.5), max(x - a * 4.5, x + a * 3.5), y - 3.5, y + 3.5, ZT - 1, ZK)
    # Kablo bağı köprüleri: çekilince gelen kuvvet sokete değil buraya biner
    for x, y in ((-25, 47.2), (36, 90.5)):
        g += kutu(x - 7, x + 7, y - 3, y + 3, ZT - 1, ZT + 5.6) - kutu(x - 5.4, x + 5.4, y - 5, y + 5, ZT, ZT + 3.8)
    g -= kutu(PX0 + 4, PX1 - 4, CX1 - D - 1, CX1 + 1, ZK - .5, 9)
    for a, b in ((PX0 - 2.2, PX0 - .2), (PX1 + .2, PX1 + 2.2)):
        g += kutu(a, b, PY0 + .2, CX1 - D + .5, ZT - 1, ZU)
    g += kutu(33, 36, CX1 - 1, CX1 + 11, Z0, ZU - 2)              # tutma kanadı
    for x, y in avida:
        g -= silz(1.25, ZU - 11, ZU + 1, x, y)
    for x, y in kvida:
        g -= silz(1.25, ZT - .6, ZK + 1, x, y)
    ekle("kutu_govde", "Çekmece", "#3b4048", (0, 0, -30), g)

    k = Pos(0, 0, ZU) * extrude(dis, UST - ZU) & kutu(-99, 99, KAP, 200, ZU, UST)
    for a, b in ((PX0 + 1, RJ_X - 9.5), (RJ_X + 9.5, PX1 - 1)):   # paneli içeriden tutan çıkıntı
        k += kutu(a, b, PY0 - 2.2, PY0 - .1, ZU - 2.5, ZU + .5)
    for x, y in avida:
        k -= silz(V3, ZU - 1, UST + 1, x, y)
    ekle("kutu_kapak", "Kart kapağı", "#4a515b", (0, 60, 90), k)
    ekle("kutu_vida", "Kart kapağı vidaları (M3)", "#9aa1a9", (0, 60, 112), [silz(1.2, ZU - 8, UST, x, y) + silz(2.75, UST, UST + 1.6, x, y) for x, y in avida])
    rz1 = ZKU + RJ_UST
    p = kutu(PX0, PX1, PY0, PY1, ZT + .2, ZU - .2)
    p -= kutu(RJ_X - RJ_G / 2 - .4, RJ_X + RJ_G / 2 + .4, PY0 - 1, PY1 + 1, rz1 - RJ_Y - .4, ZU + 1)
    ekle("kutu_panel", "Soket paneli (açıklık varsayım)", "#1d9a8a", (0, 90, 0), p)
    ekle("kart_vida", "Kartı tutan M3 vidalar", "#9aa1a9", (0, 30, 60), [silz(1.2, ZT, ZKU, x, y) + silz(2.75, ZKU, ZKU + 2, x, y) for x, y in kvida])

    # Kart ve parçaları (dizilimden)
    ekle("filtre", "Filtre kartı (şimdilik 5x7 cm)", "#2aa84a", (0, 20, 38), kutu(KX0, KX1, KY0, KY1, ZK, ZKU))
    ust = (0, 20, 44)
    for i, (ad, q, n) in enumerate(giris):
        (x, y), b = delik(*q), (n - 1) * 2.54                     # JST-XH dik soketin dış ölçüsü
        a = x - b - 2.45, x + 2.45, y - 2.9, y + 2.9
        ekle(f"soket{i + 1}", ad, "#f4f1e6", ust, kutu(*a, ZKU, ZKU + 7) - kutu(a[0] + .8, a[1] - .8, a[2] + .8, a[3] - .8, ZKU + 1, ZKU + 8))
    hx, hy = delik(13, 11)                                        # soket kartının 5'li pininin ortası
    kz0 = rz1 - RJ_Y - 1.6
    yer = [(hx + 2.54 * q, hy) for q in range(-2, 3)] + [delik(8, 16), delik(18, 16)]
    ekle("soket_karti", "Soket kartı", "#2aa84a", (0, 20, 54), kutu(hx - 14.6, hx + 14.6, hy - 2, hy + 18.6, kz0, kz0 + 1.6))
    ekle("soket_pin", "Soket kartının pinleri", "#26282c", (0, 20, 49), [kutu(x - 1.2, x + 1.2, y - 1.2, y + 1.2, ZKU, kz0) for x, y in yer])
    yz = KY1 + RJ_TASMA
    rj = kutu(RJ_X - RJ_G / 2, RJ_X + RJ_G / 2, yz - RJ_D, yz, rz1 - RJ_Y, rz1) - kutu(RJ_X - 6, RJ_X + 6, yz - 11, yz + 1, rz1 - 10.5, rz1 - 3)
    ekle("ethernet", "Ethernet soketi (yeri hesap)", "#c9ced4", (0, 20, 62), rj)

    def parca(ciftler, u, w, h):
        r = []
        for a, b in ciftler:
            (x0, y0), (x1, y1) = delik(*a), delik(*b)
            x, y, yat = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) > 1
            r.append(kutu(x - (u if yat else w), x + (u if yat else w), y - (w if yat else u), y + (w if yat else u), ZKU, ZKU + h))
        return r

    ekle("direnc", "Dirençler", "#d8b98a", ust, parca((((5, 9), (9, 9)), ((13, 5), (13, 9)), ((21, 5), (21, 9))), 3.1, 1.2, 2.4))
    ekle("kondansator", "100nF kondansatörler", "#e08a2e", ust, parca((((11, 9), (11, 7)), ((15, 9), (15, 7)), ((17, 9), (17, 7)), ((6, 14), (6, 12))), 2.5, 1.25, 6))
    (x, a), (_, b) = delik(3, 14), delik(3, 13)
    ekle("elektrolitik", "10uF kondansatör", "#26408f", ust, silz(2.5, ZKU, ZKU + 11, x, (a + b) / 2))

    # Sabit parçalar (dünya ekseni)
    k0, k1, y0, y1, z0, z1, d = -106.0, 30.0, 46.0, 60.3, -21.0, -2.8, 1.8
    kn = kutu(k0, k1, y0, y1, z0, z1) - kutu(k0 + d, k1 + 1, y0 + d, y1 + 1, z0 + d, z1 - d)
    bag = (-65.0, -25.0)
    for x in bag:                                                 # vida ayağı; kablolar altından geçer
        kn += kutu(x - 4.5, x + 4.5, y0 + 1, y1, -14.6, z1 - d + .2)
        kn -= yv_(V5, x, -10, y0 - 1, y1 + 1)
    for x in (-100, 0):
        kn -= kutu(x - 4, x + 4, 50, y1 + 1, z1 - d - 1, z1 + 1)
    ekle("kanal", "Kablo kanalı", "#3b4048", (0, -30, -25), kn, "kutu")
    ekle("kanal_pul", "Kanal vidası burcu", "#3b4048", (0, -45, -25), [yv_(5.2, x, -10, y0 - 5.6, y0) - yv_(V5, x, -10, y0 - 6, y0 + 1) for x in bag], "kutu")
    ekle("kutu_profil", "Kanalı profile bağlayan M5x25 vidalar", "#9aa1a9", (0, -60, -25),
         [yv_(2.5, x, -10, y0 - 5.6, 65.4) + yv_(4.75, x, -10, y0 - 9.3, y0 - 5.6) + kutu(x - 5, x + 5, 62.6, 65.4, -14.2, -5.8) for x in bag], "kutu")
    ay = [(x, s * 70.5) for x in (-134, 0, 134) for s in (-1, 1)]
    ekle("ayak", "TPU ayak (yükseltir, kaydırmaz)", "#23262b", (0, 0, -45), [ayak_yap(x, y) for x, y in ay], "kutu")
    ekle("vida_ayak_alt", "Ayak vidaları (M5)", "#9aa1a9", (0, 0, -70),
         [silz(2.5, ZEMIN + 5, -15.4, x, y) + silz(4.5, ZEMIN + 1.5, ZEMIN + 5, x, y) + kutu(x - 5, x + 5, y - 4.2, y + 4.2, -17.9, -15.4) for x, y in ay], "kutu")
    mx, my = MANDAL
    m = Pos(0, 0, .2) * extrude(Sketch() + sar(daire(6.4, mx, my), daire(3, 156.2, 52), daire(3, 156.2, 47)), 4)
    m += kutu(154.5, 158.5, 45, 54, -9, 1)
    ekle("mandal", "Mandal (çekmeceyi kilitler)", "#d8344f", (0, 0, 30), m - silz(V5, -1, 9, mx, my), "mandal")
    ekle("vida_mandal", "Mandal vidası (M5x10 ve pul)", "#9aa1a9", (0, 0, 55), silz(2.5, -4.9, 4.2, mx, my) + silz(4.5, 4.2, 7.7, mx, my) + kutu(mx - 5, mx + 5, my - 4.2, my + 4.2, -4.9, -2.1), "kutu")
    dx, dy = DURDUR
    q = kutu(143.4, 158.7, -79, -62.9, 0, 4) + kutu(155.2, 158.7, -79, -62.9, -14, 4) + kutu(148, 156, -65, -62.9, -12.6, -7.4)
    ekle("durdurucu", "Durdurucu (çekmece fazla çekilmesin)", "#d8344f", (40, 0, 10), q - silz(V5, -1, 9, dx, dy), "kutu")
    ekle("vida_durdur", "Durdurucu vidası (M5x10 ve pul)", "#9aa1a9", (40, 0, 40), silz(2.5, -4.9, 4, dx, dy) + silz(4.5, 4, 7.5, dx, dy) + kutu(dx - 5, dx + 5, dy - 4.2, dy + 4.2, -4.9, -2.1), "kutu")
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
        if yalniz and yalniz not in (a["grup"], b["grup"]):
            continue
        if (a["k"] == b["k"] and a["k"] in ("yay", "kablo")) or (not hepsi and a["grup"] == b["grup"]):
            continue
        if any(getattr(ba.max, e) <= getattr(bb.min, e) or getattr(bb.max, e) <= getattr(ba.min, e) for e in "XYZ"):
            continue
        n += 1
        o = sa & sb
        v = 0 if o is None else sum(x.volume for x in (o if isinstance(o, (list, ShapeList)) else [o]))
        if v > .01:
            kotu.append((a["k"], b["k"], round(v, 2)))
    return n, kotu


def cekmece_denetle():
    """Çekmeceyi beş yerde, kabloları ve mandalı açıkken bütün sabit parçalara göre denetler."""
    KP, yaz, hata = kutu_parcalari(), [], False
    sbt = [(dict(q, grup="s_" + a), [Pos(c["x"], 0, 0) * s for s in liste(q["s"])]) for a, c in PEDAL.items() for q in parcalar(a)
           if q["grup"] == "sabit" and q["k"] in ("taban", "kulak_sag", "kulak_sol", "vida_kulak_sag", "vida_kulak_sol", "vida_profil", "vida_destek", "vida_ayak")]
    sbt.append((dict(k="profil", grup="ray"), ray()))
    mx, my = MANDAL
    for t in (0, 5, 30, CEK_YOL):
        M = list(sbt)
        for q in KP:
            tasi = Pos(t, 0, 0) if q["grup"] == "cekmece" else (Pos(mx, my, 0) * Rot(0, 0, 70) * Pos(-mx, -my, 0) if q["grup"] == "mandal" and t else Location())
            M.append((q, [tasi * s for s in liste(q["s"])]))
        M += [(dict(k="kablo_" + a, grup="kablo_" + a), [boru(kablo_yolu(a, t), DEMET_R + DEMET_PAY)]) for a in PEDAL]
        kotu = [q for q in cakisma(M, t == 0)[1]]
        if kotu:
            hata = True
            yaz.append(f"çekmece {t}: {kotu}")
    yaz.append("çekmece: 4 konum denetlendi, " + ("SORUN VAR" if hata else "çakışma yok"))
    return hata, "\n".join(yaz)


def takma_denetle(ped):
    """Parçalar sırayla gerçekten yerine girebiliyor mu: her biri yukarı çekilerek sökülür, kalanlara değmemeli."""
    P, yaz = {q["k"]: liste(q["s"]) for q in parcalar(ped)}, []
    M = {k: v for k, v in P.items() if any(q["k"] == k and q["grup"] == "sabit" for q in parcalar(ped))}
    c = PEDAL[ped]
    if ped == "fren":
        M["tpu"] = [yerlesim(c, BIRAK)[0]["tpu"] * s for s in P["tpu"]]
    M = {k: v for k, v in M.items() if not k.startswith(("civata", "dayama", "yatak", "sensor", "bacak", "kablo", "kart", "vida"))}
    for k in [q for q in ("tpu", "hucre", "arka_destek", "tpu_destek", "kulak_sag", "kulak_sol") if q in M]:
        s = M.pop(k)
        for h in (.5, 2, 5, 9, 15, 25, 45, 80):
            for b, d in M.items():
                for x in s:
                    for y in d:
                        i = (Pos(0, 0, h) * x) & y
                        if i and sum(q.volume for q in i.solids()) > .05:
                            yaz.append(f"SORUN: {ped} {k} yukarı {h} mm çekilince {b} parçasına takılıyor")
    # Mil kulelerin arasından yandan giremez: iki kulak, burçlar, mil ve kollar birlikte yukarıdan iner
    birim = [Pos(0, *MIL) * x if k.startswith(("mil", "kol")) else x for k in ("mil", "kol_sag", "kol_sol", "kulak_sag", "kulak_sol", "yatak_sag", "yatak_sol") for x in P[k]]
    for h in (.5, 2, 5, 9, 15, 25):
        for x in birim:
            i = (Pos(0, 0, h) * x) & P["taban"][0]
            if i and sum(q.volume for q in i.solids()) > .05:
                yaz.append(f"SORUN: {ped} milli birim yukarı {h} mm çekilince tabana takılıyor")
    return bool(yaz), "\n".join(yaz) or f"{ped}: takma sırası denetlendi, parçalar yerine giriyor"


def denetle(ped):
    """Bir pedalı bütün delik, ön gerilim ve açılarda denetler."""
    c, P, yaz, hata = PEDAL[ped], parcalar(ped), [], False
    P = P + [dict(k="profil", grup="ray", s=[Pos(-c["x"], 0, 0) * s for s in ray()])]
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
    with ProcessPoolExecutor(2) as ex:
        for h, y in [f.result() for f in [ex.submit(cekmece_denetle)] + [ex.submit(takma_denetle, a) for a in PEDAL] + [ex.submit(denetle, a) for a in PEDAL]]:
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
    KP = kutu_parcalari() + [dict(k="kablo_" + a, ad="Sensör kablosu (üç tel sarılı)", renk="#ff9f1a", grup="kablo", s=boru(kablo_yolu(a))) for a in PEDAL]
    ust.append(Compound(label="Kart kutusu", children=[k for q in KP for k in bilesik(q["ad"], q["renk"], liste(q["s"]), 0)]))
    for q in KP[:-3]:            # kabloyu görüntüleyici çekmeceye göre kendisi çizer
        veri.append({k: v for k, v in q.items() if k != "s"} | dict(ped="kutu", g=ag(liste(q["s"]))))
    c = Compound(label="Pedal seti kavramı", children=ust)
    export_step(c, os.path.join(BURASI, "alttan_kutu.step"))
    export_stl(c, os.path.join(BURASI, "alttan_kutu.stl"), tolerance=.1, angular_tolerance=.3)
    sabit = dict(BIRAK=BIRAK, MIL=MIL, TPU_L=TPU_L, TPU_R=TPU_R, ITICI_R=ITICI_R, LA=LA, LB=LB, K_YAY=K_YAY, ON_YUK=ON_YUK, YAY_ON=YAY_ON, YAY_ARKA=YAY_ARKA, YATIS=YATIS, YAT0=YAT0, EK=(128, -48, -24), CEK_YOL=CEK_YOL, MANDAL=MANDAL, ZEMIN=ZEMIN, HALKA=HALKA, CIKIS=CIKIS, ZKABLO=ZKABLO, KABLO_IN=KABLO_IN, DEMET_R=round(DEMET_R, 2), YUZ_ON=YUZ_ARKA - YUZ_KAL)
    json.dump(dict(sabit=sabit, pedal=kayit, geo=geo, parca=veri), open(os.path.join(BURASI, "parcalar.json"), "w"),
              ensure_ascii=False, separators=(",", ":"))
    sys.exit(hata)
