"""Basılacak her parçayı baskı yönünde ayrı STL olarak baski/ klasörüne yazar; eş parçaları tek dosyada toplar.

Çalıştırma:  ~/.local/share/build123d/bin/python baski_paketi.py
"""
import json
import os
import re
import shutil

from build123d import *

import pedal_seti as p

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ters = lambda v: tuple(-q for q in v)
from baski_denetimi import YON

# Satın alınan parçadan önce ölçülecek şey ve uygun aralığı; burada olmayan parça hemen basılabilir. Anahtar: parça ya da (pedal, parça)
MIL_OLC = "mil çapı 8,0 mm olmalı (7,9 ile 8,05 arası uygun)"
RULMAN_OLC = "688ZZ rulmanın dış çapı 16,0 mm, kalınlığı 5,0 mm olmalı"
OLC = {"yatak_sag": MIL_OLC, "yatak_sol": MIL_OLC, "kol_sol": MIL_OLC,
       "kol_sag": MIL_OLC + "; mıknatıs 6,0×3,0 mm olmalı (çap en çok 6,1, kalınlık en çok 3,1)",
       ("fren", "kulak_sag"): RULMAN_OLC, ("fren", "kulak_sol"): RULMAN_OLC}
# Ürünü ya da boyu daha seçilmemiş parçalar
BEKLE = dict(kutu_govde="kart boyu ve profilin yan yuvası", kutu_kapak="kart boyu (çekmeceyle birlikte)", kutu_panel="Ethernet soketi", durdurucu="profilin yan yuvası")
YUK = {"taban", "kulak_sag", "kulak_sol", "kol_sag", "kol_sol", "tpu_destek", "arka_destek", "itici", "aci_blok", "yuz", "on_kulak_sag", "on_kulak_sol", "yatak_sag", "yatak_sol"}


def ayni(a, b):
    """İki parça baskı yönünde, düşey eksende döndürülünce birebir aynı mı? (ayna eşleri aynı sayılmaz)"""
    if abs(a.volume - b.volume) > .5:
        return False
    for w in (0, 90, 180, 270):
        i = (Rot(0, 0, w) * a) & b
        if i and abs(sum(q.volume for q in i.solids()) - b.volume) < .5:
            return True
    return False


def yatir(s, yon):
    """Parçayı baskı yönüne çevirir, tablaya oturtur ve ortalar."""
    s = Location(Plane((0, 0, 0), z_dir=yon)).inverse() * s
    b = s.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * s


if __name__ == "__main__":
    K = os.path.join(p.BURASI, "baski")
    os.makedirs(K, exist_ok=True)
    for f in os.listdir(K):                      # resim/ kalır, onu kucuk_resim.cjs yeniler
        if os.path.isfile(os.path.join(K, f)):
            os.remove(os.path.join(K, f))
    L = []
    for ped in (*p.PEDAL, "kutu"):
        for q in (p.parcalar(ped) if ped != "kutu" else p.kutu_parcalari()):
            k = q["k"]
            if k == "hucre":
                yon = (0, *p.PEDAL["fren"]["eksen"])
            elif k in YON and not (ped == "fren" and k.startswith("yatak")):      # frende rulman satın alınır
                yon = YON[k]
            else:
                continue
            ss = [yatir(s, yon) for s in p.liste(q["s"])]
            b, v = ss[0].bounding_box().size, ss[0].volume
            es = next((r for r in L if ayni(r["s"], ss[0])), None)
            if es:
                es["adet"] += len(ss)
                es["ped"] |= {ped}
                es["say"][ped] = es["say"].get(ped, 0) + len(ss)
            else:
                L.append(dict(k=k, ad=q["ad"], renk=q["renk"], ped={ped}, say={ped: len(ss)}, adet=len(ss), s=ss[0], boy=[round(c) for c in (b.X, b.Y, b.Z)], cm3=v / 1000))
    for r in L:
        if r["k"].startswith("on_kulak"):          # sağ ve sol ayna eşi, aynı adla karışmasın
            r["ad"] += " (sağ)" if r["k"].endswith("sag") else " (sol)"
        n = "ortak" if len(r["ped"]) > 1 else next(iter(r["ped"]))
        r["dosya"] = f"{n}_{r['k']}_x{r['adet']}.stl"
        r["malzeme"] = "TPU" if r["k"] in ("tpu", "ayak") else "PLA+ ya da PETG" if r["k"] in YUK else "PLA"
        r["doluluk"] = "%100" if r["k"] in YUK and r["k"] != "yuz" and r["dosya"] not in ("gaz_taban_x1.stl", "debriyaj_arka_destek_x1.stl") else "%20 (denenecek)" if r["k"] == "tpu" else "%40" if r["k"] in ("yuz", "ayak", "hucre", "taban", "arka_destek") else "%20"
        r["duvar"] = 6 if r["k"] in YUK else 4 if r["k"] in ("mandal", "durdurucu", "hucre", "ayak") else 3
        r["bekle"] = r["k"] in BEKLE
        r["olc"] = BEKLE.get(r["k"]) or OLC.get(r["k"]) or next((OLC[a, r["k"]] for a in r["ped"] if (a, r["k"]) in OLC), "")
        export_stl(r["s"], os.path.join(K, r["dosya"]), tolerance=.03, angular_tolerance=.1)
        r["ped"] = sorted(r["ped"])
    json.dump([{a: r[a] for a in ("dosya", "ad", "ped", "say", "adet", "malzeme", "doluluk", "duvar", "boy", "cm3", "olc")} for r in L],
              open(os.path.join(K, "liste.json"), "w"), ensure_ascii=False, indent=1)
    # Dilimleyicinin verdiği süre ve gramlar (varsa) ile liste sayfası
    f = os.path.join(p.BURASI, "dilim.json")
    D = json.load(open(f)) if os.path.exists(f) else {}
    PAD = dict(gaz="Gaz", fren="Fren", debriyaj="Debriyaj", kutu="Çekmece ve gövde")
    NOT = dict(gaz="Yalnız gaz pedalını denemek için bu bölüm yeter, çekmece parçaları gerekmez.", fren="", debriyaj="",
               kutu="Bunlar tek bir pedala ait değil: kart çekmecesi, kablo kanalı ve bütün setin ayakları.")
    sn = lambda t: sum(int(a) * dict(d=86400, h=3600, m=60, s=1)[b] for a, b in re.findall(r"(\d+)([dhms])", t))
    grup = {a: sorted((r for r in L if a in r["ped"]), key=lambda r: (r["bekle"], bool(r["olc"]))) for a in PAD}

    def sure(t):
        dk = round(sn(t) / 60)
        return f"{dk // 60} sa {dk % 60} dk" if dk >= 60 else f"{dk} dk"

    def ozet(a, S):
        g = sum(D.get(r["dosya"], {}).get("gram", 0) * r["say"][a] for r in S)
        t = sum(sn(D.get(r["dosya"], {}).get("sure", "")) * r["say"][a] for r in S)
        return f'{sum(r["say"][a] for r in S)} parça, yaklaşık {g} g, {t / 3600:.0f} saat'

    def kart(a, r):
        """Bir parçanın kartı; ortak dosyada yalnız bu pedala gereken adet yazılır."""
        d, n = D.get(r["dosya"]) or {}, r["dosya"][:-4]
        satir = {"Malzeme": r["malzeme"], "Duvar": r["duvar"], "Doluluk": r["doluluk"], "Boy": "×".join(map(str, r["boy"])) + " mm", "Baskı": f'{sure(d["sure"])}, {d["gram"]} g' if d else "-"}
        return (f'<li class="kart"><a class="res" href="#incele={a}/{n}" tabindex="-1" aria-hidden="true"><img src="resim/{n}.jpg" alt="" width="640" height="480" loading="lazy"></a><div class="yan">'
                f'<div class="ad"><h4>{r["ad"]}</h4><span class="adet">{r["say"][a]} adet</span></div>' + (f'<small>Bütün sette {r["adet"]} adet</small>' if len(r["ped"]) > 1 else "")
                + (f'<p class="olc">{"Ölçü bekliyor" if r["bekle"] else "Önce ölç"}: {r["olc"]}</p>' if r["olc"] else "") + "<dl>" + "".join(f"<dt>{q}<dd>{w}" for q, w in satir.items())
                + f'</dl><div class="dug"><a class="inc" href="#incele={a}/{n}" aria-label="{r["ad"]}, 3D incele">3D incele</a><a href="{r["dosya"]}" download aria-label="{r["ad"]}, STL indir">STL indir</a></div></div></li>')

    def bolum(a):
        h = f'<section id="b-{a}"><h2>{PAD[a]}</h2>' + (f"<p>{NOT[a]}</p>" if NOT[a] else "")
        for ad, S in (("Hemen basılabilir", [r for r in grup[a] if not r["olc"]]), ("Aldığın parçayı ölç, sonra bas", [r for r in grup[a] if r["olc"] and not r["bekle"]]), ("Ölçü bekliyor", [r for r in grup[a] if r["bekle"]])):
            if not S:
                continue
            h += f'<div class="grup"><h3>{ad}</h3><span>{ozet(a, S)}</span></div><ul>{"".join(kart(a, r) for r in S)}</ul>'
        return h + "</section>"
    # Sayfa içinde canlı inceleme: STL yalnız düğmeye basılınca yüklenir
    B = [dict(ped=a, dosya=r["dosya"], ad=r["ad"], renk=[int(r["renk"][i:i + 2], 16) / 255 for i in (1, 3, 5)], bilgi=f'{PAD[a]} · {r["say"][a]} adet · {"x".join(map(str, r["boy"]))} mm · {r["malzeme"]}') for a in PAD for r in grup[a]]
    inceleme = open(os.path.join(p.BURASI, "baski_inceleme.html"), encoding="utf-8").read().replace("/*LISTE*/", json.dumps(B, ensure_ascii=False))
    # Baskı tablası sayfası: ortak modül ../BASKI_TABLASI, verisi baski/tabla.json
    json.dump(dict(tabla=220, baglar=[dict(ad="Ana sayfa", yol="../../"), dict(ad="Parça listesi", yol="../baski/"), dict(ad="3D model", yol="../")], gruplar=[dict(k=a, ad=PAD[a]) for a in PAD],
                   parcalar=[dict(dosya=r["dosya"], ad=r["ad"], resim=f"resim/{r['dosya'][:-4]}.jpg", adet=r["say"], malzeme=r["malzeme"], boy=r["boy"], olc=("Ölçü bekliyor: " if r["bekle"] else "Önce ölç: ") + r["olc"] if r["olc"] else "", gram=D.get(r["dosya"], {}).get("gram", 0),
                                  dk=round(sn(D.get(r["dosya"], {}).get("sure", "")) / 60), renk=[round(int(r["renk"][i:i + 2], 16) / 255, 3) for i in (1, 3, 5)]) for r in sorted(L, key=lambda r: (r["bekle"], bool(r["olc"])))]),
              open(os.path.join(K, "tabla.json"), "w"), ensure_ascii=False, indent=1)
    MODUL, T = os.path.join(p.BURASI, "..", "BASKI_TABLASI"), os.path.join(p.BURASI, "tabla")
    os.makedirs(T, exist_ok=True)
    shutil.copy(os.path.join(MODUL, "gorucu.js"), T)
    open(os.path.join(T, "index.html"), "w", encoding="utf-8").write(open(os.path.join(MODUL, "tabla.html"), encoding="utf-8").read().replace("/*LISTE*/", "../baski/tabla.json"))
    sayfa = open(os.path.join(p.BURASI, "baski_sayfa.html"), encoding="utf-8").read()
    for a, b in (("SEKME", "".join(f'<a href="#{a}">{PAD[a]}<span>{sum(r["say"][a] for r in grup[a])}</span></a>' for a in PAD)), ("BOLUM", "".join(map(bolum, PAD))), ("INCELEME", inceleme)):
        sayfa = sayfa.replace(f"<!--{a}-->", b)
    open(os.path.join(K, "index.html"), "w", encoding="utf-8").write(sayfa)
    for r in L:
        print(f"{r['dosya']:34} {r['adet']} {r['boy']} {r['cm3']:.1f} cm3 {r['malzeme']} {r['doluluk']} | {r['olc'] or 'basılabilir'}")
