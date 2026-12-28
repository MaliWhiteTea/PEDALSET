"""Fren pedalı KAVRAM modeli (build123d). Baskıya hazır tasarım değildir.

Çalıştırma:  ~/.local/share/build123d/bin/python fren_pedali.py
Üretir: STEP + STL (bırakılmış / basılmış) ve parcalar.json (goruntuleyici_yap.py kullanır).

Eksenler (mm): x = yanlamasına, y = sürücüden uzağa, z = yukarı.
Ölçüler MODELLER klasöründeki STL'lerden: taban 81x155, kol 8 mm kalın, iki kol arası 17,
yay bağlantısı milden 69 mm yukarıda ve 15 mm arkada, pedal yüzü 52x78.
"""
import itertools
import json
import math
import os
import sys

from build123d import *

BURASI = os.path.dirname(os.path.abspath(__file__))

# --- ana ölçüler -----------------------------------------------------------
BIRAK, BAS = -5.0, 17.0            # kolun dikeyden açısı; toplam 22 derece döner
MIL = (-61.5, 20.0)                # dönme mili (y, z)
ARKA = (63.1, 20.0)                # arka destek pimi (y, z)
TABAN_K = 8.0
KOL_IC, KOL_DIS = 8.5, 16.5        # kolların iç / dış yüzü (x)
KULAK_IC, KULAK_DIS = 17.0, 25.0
YAY_U, YAY_V = 69.0, 15.0          # yay piminin kol üstündeki yeri
MIK_R = 28.0                       # mıknatısların mile uzaklığı
MIK_D, MIK_H = 6.0, 3.0
SENSOR_BOSLUK = 3.0                # mıknatıs yüzü ile sensör arası
KAUCUK_L, KAUCUK_EZ = 18.0, 4.0    # boyu, tam basınca ezilme
GOVDE0, KAUCUK0 = 10.0, 28.0       # arka pimden uzaklıklar
PUL = 3.0
FLANS = 14.0                       # yayın ön oturma yüzü (ön pimden)


def kinematik(aci):
    """Kol açısından yay hattının ön pimi, boyu ve yönü."""
    t = math.radians(aci)
    p = (MIL[0] + YAY_U * math.sin(t) + YAY_V * math.cos(t),
         MIL[1] + YAY_U * math.cos(t) - YAY_V * math.sin(t))
    dy, dz = ARKA[0] - p[0], ARKA[1] - p[1]
    L = math.hypot(dy, dz)
    return p, L, (dy / L, dz / L)


L0, L1 = kinematik(BIRAK)[1], kinematik(BAS)[1]
MANSON_UC = L1 - KAUCUK0 - KAUCUK_L - PUL + KAUCUK_EZ   # sert temasın başladığı uç
CUBUK_UC = L1 - 12.5
YAY_L0 = L0 - KAUCUK0 - KAUCUK_L - PUL - FLANS


# --- yardımcılar -----------------------------------------------------------
def silx(r, x0, x1, y=0.0, z=0.0):
    return Plane((x0, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(Circle(r), x1 - x0)


def silz(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * extrude(Circle(r), z1 - z0)


def kutu(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def yan_levha(sekil, x0, x1):
    """(y, z) düzlemindeki çizimi x yönünde kalınlaştırır."""
    return Plane((x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(sekil, x1 - x0)


def daire(r, y, z):
    return Pos(y, z) * Circle(r)


def dikd(y0, y1, z0, z1):
    return Pos((y0 + y1) / 2, (z0 + z1) / 2) * Rectangle(y1 - y0, z1 - z0)


def sar(*s):
    """Şekillerin dış zarfı."""
    return make_hull([e for q in s for e in q.edges()])


def vida_x(r, x0, x1, y, z, bas_r, bas_h):
    s = silx(r, x0, x1, y, z) + silx(bas_r, x1, x1 + bas_h, y, z)
    somun = Plane((x0 - bas_h, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(RegularPolygon(bas_r, 6), bas_h)
    return s + somun


# --- parçalar --------------------------------------------------------------
# (anahtar, ad, renk, grup, patlatma yönü, şekil). Gruplar: sabit, kol, on, arka, pul, yay, kaucuk
def parcalar():
    P = []

    def ekle(k, ad, renk, grup, pat, s):
        P.append(dict(k=k, ad=ad, renk=renk, grup=grup, pat=pat, s=s))

    # Alüminyum sigma profiller (20x20, sadeleştirilmiş kesit)
    kesit = Rectangle(20, 20) - Circle(2.5)
    for a in range(4):
        kesit -= Rot(0, 0, 90 * a) * (Pos(0, 9) * Rectangle(6, 2.02) + Pos(0, 6.5) * Rectangle(9, 3))
    ray = Plane((-70, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * extrude(kesit, 140)
    ekle("profil", "Alüminyum profil", "#c3c8ce", "sabit", (0, 0, -45),
         [Pos(0, s * 70.5, -10) * ray for s in (-1, 1)])

    # Taban
    y0 = MIL[0]
    t = extrude(RectangleRounded(56, 155, 6), TABAN_K)
    for s in (-1, 1):
        t += Pos(0, s * 70.5, 0) * extrude(RectangleRounded(81, 14, 6.9), TABAN_K)
        for sx in (-1, 1):
            t -= silz(2.75, -1, 9, sx * 33.5, s * 70.5)
            t -= kutu(sx * 21 - 4.15, sx * 21 + 4.15, y0 - 9.15, y0 + 25.15, -1, 9)
            t -= kutu(sx * 21 - 4.15, sx * 21 + 4.15, y0 - 14.15, y0 + 30.15, -1, 4.15)
            t -= silz(1.65, -1, 9, sx * 21, ARKA[0])
    ekle("taban", "Taban", "#3b4048", "sabit", (0, 0, -18), t)

    # Kulaklar: yatık basılır, T ayağı alttan tabana girer, profil altta kilitler
    orta = math.radians((BIRAK + BAS) / 2)
    sy, sz = y0 + MIK_R * math.sin(orta), MIL[1] + MIK_R * math.cos(orta)
    for sx, k, ad in ((-1, "kulak_sol", "Sol kulak"), (1, "kulak_sag", "Sağ kulak (sensörlü)")):
        g = sar(dikd(y0 - 9, y0 + 25, 8.2, 9), daire(13, y0, MIL[1]))
        g = Sketch() + g + dikd(y0 - 9, y0 + 25, 3, 9) + dikd(y0 - 14, y0 + 30, 0, 4)
        if sx > 0:
            g += sar(daire(12, y0, MIL[1]), daire(11, sy, sz))
        x0, x1 = (KULAK_IC, KULAK_DIS) if sx > 0 else (-KULAK_DIS, -KULAK_IC)
        s = yan_levha(g, x0, x1) - silx(6, x0 - 1, x1 + 1, *MIL)
        s -= silx(8, 20, 26, *MIL) if sx > 0 else silx(8, -26, -20, *MIL)
        if sx > 0:
            s -= kutu(16, 26, sy - 3.5, sy + 3.5, sz - 3.5, sz + 3.5)
        ekle(k, ad, "#2f7fd1", "sabit", (sx * 42, 0, 0), s)
        bx = 20 if sx > 0 else -25
        rul = silx(8, bx, bx + 5, *MIL) - silx(4, bx - 1, bx + 6, *MIL)
        for q in (bx - .01, bx + 4.51):      # bilezikler arası kanal, rulman gibi görünsün
            rul -= silx(6.8, q, q + .5, *MIL) - silx(5.2, q, q + .5, *MIL)
        ekle("rulman_" + k[6:], "688ZZ rulman (8x16x5)", "#e8c33a", "sabit", (sx * 62, 0, 0), rul)
        ekle("bilezik_" + k[6:], "Mil bileziği", "#8d949c", "sabit", (sx * 80, 0, 0),
             silx(6, 25.2, 31.2, *MIL) - silx(4, 25, 32, *MIL) if sx > 0
             else silx(6, -31.2, -25.2, *MIL) - silx(4, -32, -25, *MIL))

    # Mil (kolla birlikte döner; yuvarlak olduğu için dönüşü çizimde fark edilmez)
    ekle("mil", "8 mm düz mil", "#eef1f4", "kol", (0, -38, -14), silx(4, -32, 32))

    # Kollar: yerel eksen (x, v = arka, u = yukarı), mil orijinde
    zarf = sar(daire(11, 0, 0), daire(9, 0, 76))
    for sx, k, ad in ((-1, "kol_sol", "Sol kol"), (1, "kol_sag", "Sağ kol (mıknatıslı)")):
        x0, x1 = (KOL_IC, KOL_DIS) if sx > 0 else (-KOL_DIS, -KOL_IC)
        kg = Sketch() + zarf + sar(daire(7, YAY_V, YAY_U), daire(9, 0, YAY_U - 4))
        s = yan_levha(kg, x0, x1) - silx(4, x0 - 1, x1 + 1) - silx(2.55, x0 - 1, x1 + 1, YAY_V, YAY_U)
        for u in (58, 77):
            s -= silx(2.05, x0 - 1, x1 + 1, 0, u)
        # mile sıkan setskur deliği (sürücü tarafından)
        s -= Plane((sx * 12.5, 0, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(Circle(1.25), 14)
        if sx > 0:
            for q in (-1, 1):
                a = q * math.radians((BAS - BIRAK) / 2)
                s -= silx(MIK_D / 2, x1 - MIK_H, x1 + 1, MIK_R * math.sin(a), MIK_R * math.cos(a))
        ekle(k, ad, "#d8344f", "kol", (sx * 22, -30, 12), s)
    ekle("setskur", "Setskur (kolu mile kilitler)", "#6c737b", "kol", (0, -62, 12),
         [Plane((sx * 12.5, -4, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(Circle(1.25), 6) for sx in (-1, 1)])
    for q, k, renk, ad in ((1, "miknatis_n", "#ff3b30", "Mıknatıs (N dışa)"), (-1, "miknatis_s", "#7d5cff", "Mıknatıs (S dışa)")):
        a = q * math.radians((BAS - BIRAK) / 2)
        ekle(k, ad, renk, "kol", (33, -30, 12),
             silx(MIK_D / 2, KOL_DIS - MIK_H, KOL_DIS, MIK_R * math.sin(a), MIK_R * math.cos(a)))

    # Pedal yüzü: hafif kavisli levha + kolların arasına giren blok
    R = 170.0
    yuz = yan_levha(daire(R, -21 + R, 85) - daire(R - 6, -21 + R, 85), -26, 26)
    kes = Plane((0, 0, 85), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(RectangleRounded(52, 78, 7), 30)
    yuz = yuz & kes
    blok = kutu(-8.4, 8.4, -15.5, 4.5, 50, 84)
    yuz = yuz + blok
    for u in (58, 77):
        yuz -= silx(2.05, -10, 10, 0, u)
    ekle("yuz", "Pedal yüzü", "#23262b", "kol", (0, -75, 28), yuz)
    ekle("vida_yuz", "Pedal yüzü vidaları (M4)", "#9aa1a9", "kol", (72, -45, 24),
         [vida_x(2, -KOL_DIS, KOL_DIS, 0, u, 3.5, 3) for u in (58, 77)])
    ekle("pim_on", "Yayın ön pimi (M5)", "#9aa1a9", "kol", (84, 10, 22),
         vida_x(2.5, -KOL_DIS, KOL_DIS, YAY_V, YAY_U, 4.25, 3.5))

    # Yay hattı: yerel z ekseni ön pimden arka pime bakar
    on = silx(7, -8, 8) + kutu(-8, 8, -7, 7, 0, 10.5) + silz(16, 10, FLANS) + silz(7, FLANS, MANSON_UC)
    on -= silx(2.55, -9, 9)
    on -= silz(4, 8, MANSON_UC + 1)
    ekle("yay_basi", "Yay başı (içi sert dayama)", "#1d9a8a", "on", (0, 0, -12), on)
    ekle("cubuk", "Kılavuz çubuk", "#dfe3e8", "on", (0, 0, 34), silz(4, 8, CUBUK_UC))

    # Arka gövde: yerel z arka pimden öne bakar
    ar = silx(7, -8, 8) + kutu(-8, 8, -7, 7, 0, 10.5) + silz(16, GOVDE0, KAUCUK0 + 4)
    ar -= silz(14.5, KAUCUK0, KAUCUK0 + 5)
    ar -= silz(4.3, 11.5, KAUCUK0 + 1)
    ar -= silx(2.55, -9, 9)
    ekle("arka_yuva", "Kauçuk yuvası", "#1d9a8a", "arka", (0, 0, 14), ar)

    # Arka destek
    d = Sketch() + sar(daire(8, *ARKA), dikd(ARKA[0] - 8, ARKA[0] + 13, 12.5, 13)) + dikd(ARKA[0] - 8, ARKA[0] + 13, TABAN_K, 13)
    ds = None
    for sx in (-1, 1):
        x0, x1 = (8.5, 15) if sx > 0 else (-15, -8.5)
        e = yan_levha(d, x0, x1)
        ds = e if ds is None else ds + e
    ds += kutu(-26, 26, ARKA[0] - 8, ARKA[0] + 13, TABAN_K, 12)
    ds -= silx(2.55, -20, 20, *ARKA)
    for sx in (-1, 1):
        ds -= silz(2.05, 5, 14, sx * 21, ARKA[0])
    ekle("arka_destek", "Arka destek", "#7a52b3", "sabit", (0, 60, 0), ds)
    ekle("pim_arka", "Arka pim (M5)", "#9aa1a9", "sabit", (60, 60, 0), vida_x(2.5, -15, 15, *ARKA, 4.25, 3.5))
    ekle("vida_destek", "Destek vidaları (M4)", "#9aa1a9", "sabit", (0, 60, 32),
         [silz(1.65, 1, 12, sx * 21, ARKA[0]) + silz(3.5, 12, 15, sx * 21, ARKA[0]) for sx in (-1, 1)])
    ekle("vida_profil", "Profil vidaları (M5) ve T somun", "#9aa1a9", "sabit", (0, 0, 40),
         [silz(2.5, -4.9, TABAN_K, a * 33.5, b * 70.5) + silz(4.5, TABAN_K, TABAN_K + 4, a * 33.5, b * 70.5)
          + kutu(a * 33.5 - 5, a * 33.5 + 5, b * 70.5 - 4.2, b * 70.5 + 4.2, -4.9, -2.1)
          for a in (-1, 1) for b in (-1, 1)])

    # Sensör: sağ kulaktaki pencerede, küçük taşıyıcı kart üstünde
    x0 = KOL_DIS + SENSOR_BOSLUK
    sen = kutu(x0, x0 + 1.5, sy - 2, sy + 2, sz - 1.5, sz + 1.5)
    ekle("sensor", "SS49E hall sensörü (sabit)", "#111111", "sabit", (52, 0, 30), sen)
    ekle("bacak", "Sensör bacakları", "#d9b44a", "sabit", (56, 0, 30),
         [kutu(x0 + 1.5, 25, sy + q - .22, sy + q + .22, sz - .2, sz + .2) for q in (-1.27, 0, 1.27)])
    ekle("kart", "Sensör kartı", "#2aa84a", "sabit", (62, 0, 30),
         kutu(25, 26.6, sy - 8, sy + 8, sz - 7, sz + 8))
    return P


def yay_yap(L, tur=9, r=11.0, tel=1.25):
    h = L - 2 * tel - .1
    yol = Pos(0, 0, tel + .05) * Helix(h / tur, h, r)
    return sweep(Plane(yol @ 0, z_dir=yol % 0) * Circle(tel), yol, frame=SweepFrame.FRENET)


def kaucuk_yap(L):
    r = math.sqrt(4.6 ** 2 + (12 ** 2 - 4.6 ** 2) * KAUCUK_L / L)   # hacim korunur
    return silz(r, 0, L) - silz(4.6, -1, L + 1)


def pul_yap():
    return silz(15, 0, PUL) - silz(4.3, -1, PUL + 1)


EK = (("yay", "Geri itme yayı", "#f2f2f2", (0, 0, 78)),
      ("pul", "Çelik pul", "#8d949c", (0, 0, 42)),
      ("kaucuk", "Sert kauçuk", "#ff9500", (0, 0, 28)))


def yerlesim(aci):
    """Verilen açı için grup konumları ve yay / kauçuk boyları."""
    p, L, (ay, az) = kinematik(aci)
    ez = max(0.0, MANSON_UC - (L - KAUCUK0 - KAUCUK_L - PUL))
    kl = KAUCUK_L - ez
    on = Location(Plane((0, p[0], p[1]), x_dir=(1, 0, 0), z_dir=(0, ay, az)))
    arka = Location(Plane((0, *ARKA), x_dir=(1, 0, 0), z_dir=(0, -ay, -az)))
    G = dict(sabit=Location(), kol=Pos(0, *MIL) * Rot(-aci, 0, 0), on=on, arka=arka,
             yay=on * Pos(0, 0, FLANS), kaucuk=arka * Pos(0, 0, KAUCUK0),
             pul=arka * Pos(0, 0, KAUCUK0 + kl))
    return G, L - KAUCUK0 - kl - PUL - FLANS, kl


def liste(s):
    return s if isinstance(s, list) else [s]


def montaj(P, aci):
    G, yl, kl = yerlesim(aci)
    out = [(q["k"], q["ad"], q["renk"], [G[q["grup"]] * s for s in liste(q["s"])]) for q in P]
    for (k, ad, renk, _), s in zip(EK, (yay_yap(yl), pul_yap(), kaucuk_yap(kl))):
        out.append((k, ad, renk, [G[k] * s]))
    return out


def cakisma(M):
    """Çiftlerin ortak hacmi (mm3); yüzey teması sıfır hacimdir."""
    kati = [(k, s, s.bounding_box()) for k, _, _, ss in M for s in ss]
    kotu, n = [], 0
    for (a, sa, ba), (b, sb, bb) in itertools.combinations(kati, 2):
        if any(getattr(ba.max, e) <= getattr(bb.min, e) or getattr(bb.max, e) <= getattr(ba.min, e) for e in "XYZ"):
            continue
        n += 1
        c = sa & sb
        v = 0 if c is None else sum(x.volume for x in (c if isinstance(c, (list, ShapeList)) else [c]))
        if v > .01:
            kotu.append((a, b, round(v, 3)))
    return n, kotu


def bilesik(M, ad):
    ust = []
    for k, isim, renk, ss in M:
        for i, s in enumerate(ss):
            c = Compound(s.solids()) if len(s.solids()) > 1 else s.solids()[0]
            c.label = isim + (f" {i + 1}" if len(ss) > 1 else "")
            c.color = Color(renk)
            ust.append(c)
    return Compound(label=ad, children=ust)


if __name__ == "__main__":
    P = parcalar()
    for q in P:
        for s in liste(q["s"]):
            assert s.is_valid and s.volume > 0, q["k"]
            if len(s.solids()) != 1:
                print("UYARI: tek parça değil:", q["k"], len(s.solids()))
    temas = next(a / 100 for a in range(int(BIRAK * 100), int(BAS * 100) + 1)
                 if MANSON_UC >= kinematik(a / 100)[1] - KAUCUK0 - KAUCUK_L - PUL)
    print(f"yay hattı {L0:.1f} -> {L1:.1f} mm, kauçuk {temas - BIRAK:.1f} derecede devreye giriyor")
    hata = False
    for i in range(5):
        aci = BIRAK + (BAS - BIRAK) * i / 4
        n, kotu = cakisma(montaj(P, aci))
        print(f"açı {aci - BIRAK:4.1f}: {n} yakın çift denetlendi, çakışan: {kotu or 'yok'}")
        hata |= bool(kotu)
    for ad, aci in (("birakilmis", BIRAK), ("basilmis", BAS)):
        c = bilesik(montaj(P, aci), "Fren pedalı kavramı - " + ad)
        export_step(c, os.path.join(BURASI, f"fren_pedali_{ad}.step"))
        export_stl(c, os.path.join(BURASI, f"fren_pedali_{ad}.stl"), tolerance=.05, angular_tolerance=.25)

    # Görüntüleyici verisi: parçalar kendi yerel eksenlerinde
    veri = []
    G, yl, kl = yerlesim(BIRAK)
    hepsi = [dict(q) for q in P] + [dict(k=k, ad=ad, renk=r, grup=k, pat=pt, s=s) for (k, ad, r, pt), s in
                                    zip(EK, (yay_yap(yl), pul_yap(), kaucuk_yap(kl)))]
    for q in hepsi:
        v, f = [], []
        for s in liste(q.pop("s")):
            vs, fs = s.tessellate(.08, .25)
            b = len(v) // 3
            v += [round(c, 3) for p in vs for c in (p.X, p.Y, p.Z)]
            f += [i + b for t in fs for i in t]
        veri.append(dict(q, v=v, f=f))
    sabit = dict(BIRAK=BIRAK, BAS=BAS, MIL=MIL, ARKA=ARKA, YAY_U=YAY_U, YAY_V=YAY_V, KAUCUK0=KAUCUK0, KAUCUK_L=KAUCUK_L,
                 PUL=PUL, FLANS=FLANS, MANSON_UC=MANSON_UC, YAY_L0=yl)
    json.dump(dict(sabit=sabit, parca=veri), open(os.path.join(BURASI, "parcalar.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    sys.exit(hata)
