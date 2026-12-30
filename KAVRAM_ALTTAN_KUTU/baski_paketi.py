"""Basılacak her parçayı baskı yönünde ayrı STL olarak baski/ klasörüne yazar; eş parçaları tek dosyada toplar.

Çalıştırma:  ~/.local/share/build123d/bin/python baski_paketi.py
"""
import json
import os
import shutil

from build123d import *

import pedal_seti as p

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ters = lambda v: tuple(-q for q in v)
from baski_denetimi import YON

# Önce ölçülmesi gereken şey; burada olmayan parça şimdiden basılabilir
OLC = dict(kulak_sag="mil yatağı (burç ya da 688ZZ) ve sensör", kulak_sol="mil yatağı (burç ya da 688ZZ)", yatak_sag="8 mm mil", yatak_sol="8 mm mil",
           kol_sag="8 mm mil ve mıknatıs", kol_sol="8 mm mil", taban="sensör kablosunun kalınlığı", sensor_kapak="sensör kartı ve kablo",
           kanal="sensör kablosunun kalınlığı", kutu_govde="profilin yan yuvası ve kart boyu", kutu_kapak="kart boyu (çekmeceyle birlikte)",
           kutu_panel="Ethernet soketi", durdurucu="profilin yan yuvası")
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
    shutil.rmtree(K, ignore_errors=True)
    os.makedirs(K)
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
            else:
                L.append(dict(k=k, ad=q["ad"], ped={ped}, adet=len(ss), s=ss[0], boy=[round(c) for c in (b.X, b.Y, b.Z)], cm3=v / 1000))
    for r in L:
        n = "ortak" if len(r["ped"]) > 1 else next(iter(r["ped"]))
        r["dosya"] = f"{n}_{r['k']}_x{r['adet']}.stl"
        r["malzeme"] = "TPU" if r["k"] in ("tpu", "ayak") else "PLA+ ya da PETG" if r["k"] in YUK else "PLA"
        r["doluluk"] = "%100" if r["k"] in YUK and r["k"] != "yuz" and r["dosya"] not in ("gaz_taban_x1.stl", "debriyaj_arka_destek_x1.stl") else "%20 (denenecek)" if r["k"] == "tpu" else "%40" if r["k"] in ("yuz", "ayak", "hucre", "taban", "arka_destek") else "%20"
        r["duvar"] = 6 if r["k"] in YUK else 4 if r["k"] in ("mandal", "durdurucu", "hucre", "ayak") else 3
        r["olc"] = OLC.get(r["k"], "")
        export_stl(r["s"], os.path.join(K, r["dosya"]), tolerance=.03, angular_tolerance=.1)
        r["ped"] = sorted(r["ped"])
    json.dump([{a: r[a] for a in ("dosya", "ad", "ped", "adet", "malzeme", "doluluk", "duvar", "boy", "cm3", "olc")} for r in L],
              open(os.path.join(K, "liste.json"), "w"), ensure_ascii=False, indent=1)
    # Dilimleyicinin verdiği süre ve gramlar (varsa) ile liste sayfası
    f = os.path.join(p.BURASI, "dilim.json")
    D = json.load(open(f)) if os.path.exists(f) else {}
    PAD = dict(debriyaj="Debriyaj", fren="Fren", gaz="Gaz", kutu="Çekmece ve gövde")

    def tablo(S):
        h = "<table><tr><th>Parça<th>Yeri<th>Adet<th>Malzeme<th>Duvar<th>Doluluk<th>Boy (mm)<th>Süre ve ağırlık (tanesi)<th>Önce ölç"
        for r in S:
            d = D.get(r["dosya"]) or {}
            h += (f'<tr><td><a href="{r["dosya"]}" download>{r["ad"]}</a><br><a class="inc" href="#incele={r["dosya"][:-4]}" aria-label="{r["ad"]}, 3D incele">3D incele</a><td>{", ".join(PAD[a] for a in r["ped"])}<td>{r["adet"]}<td>{r["malzeme"]}<td>{r["duvar"]}'
                  f'<td>{r["doluluk"]}<td>{"x".join(map(str, r["boy"]))}<td>{d.get("sure", "-")}, {d.get("gram", "-")} g<td>{r["olc"] or "gerekmez"}')
        return h + "</table>"
    simdi, sonra = [r for r in L if not r["olc"]], [r for r in L if r["olc"]]
    # Sayfa içinde canlı inceleme: STL yalnız düğmeye basılınca yüklenir
    B = [dict(dosya=r["dosya"], ad=r["ad"], bilgi=f'{", ".join(PAD[a] for a in r["ped"])} · {r["adet"]} adet · {"x".join(map(str, r["boy"]))} mm · {r["malzeme"]}') for r in simdi + sonra]
    inceleme = open(os.path.join(p.BURASI, "baski_inceleme.html"), encoding="utf-8").read().replace("/*LISTE*/", json.dumps(B, ensure_ascii=False))
    open(os.path.join(K, "index.html"), "w", encoding="utf-8").write(f"""<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Baskı parçaları</title><style>body{{font:15px/1.5 system-ui,sans-serif;margin:24px auto;max-width:1100px;padding:0 16px;color:#1d232b}}div{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{text-align:left;padding:5px 8px;border-bottom:1px solid #dde3e9;vertical-align:top}}a{{color:#1d5fa8}}
a.inc{{display:inline-block;margin:4px 0 2px;padding:5px 11px;border-radius:6px;background:#1d5fa8;color:#fff;text-decoration:none;white-space:nowrap}}
#inc{{position:fixed;inset:0;width:100vw;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;overflow:hidden;background:#e9eef3;color:#1d232b}}#itv{{width:100%;height:100%;display:block;touch-action:none;cursor:grab}}
#inc header{{position:absolute;left:14px;top:12px;right:120px;pointer-events:none}}#inc header b{{display:block;font-size:18px}}#inc header span{{font-size:13px;color:#46515d}}#ikap{{position:absolute;right:12px;top:12px}}#idur{{position:absolute;left:0;right:0;top:45%;text-align:center;pointer-events:none;padding:0 20px}}
#inc footer{{position:absolute;left:0;right:0;bottom:0;padding:8px 12px 12px;display:flex;flex-wrap:wrap;gap:6px;justify-content:center;background:#ffffffd9}}#inc footer small{{width:100%;text-align:center;color:#46515d}}
#inc button{{font:inherit;font-size:14px;padding:7px 11px;border:1px solid #b9c2cc;border-radius:6px;background:#fff;color:#1d232b;cursor:pointer}}#inc button[aria-pressed=true]{{background:#1d232b;color:#fff}}.dokun{{display:none}}@media(pointer:coarse){{.dokun{{display:inline}}.fare{{display:none}}}}</style>
<h1>Baskı parçaları</h1><p><a href="../">3D modele dön</a></p>
<p>Parçayı indirmeden görmek için yanındaki <b>3D incele</b> düğmesine bas. Dosyayı indirmek için adına bas.</p>
<p>Her dosya baskı yönünde duruyor, çevirmeden ve destek açmadan basılır. Hepsi 22x22 cm tablaya sığar. Katman 0,2 mm, uç 0,4 mm. Süreler Creality Ender-3 V3 KE ayarıyla hesaplandı, senin yazıcında değişir.</p>
<h2>Şimdiden basılabilir</h2><p>Bu parçalar ölçülmemiş bir şeye bağlı değil. Ayak, mandal ve fren desteği bu çekmeceli sürüme özeldir.</p><div>{tablo(simdi)}</div>
<h2>Önce ölç</h2><p>Bunlar daha ölçülmemiş bir parçaya bağlı. Ölçü gelince dosya güncellenecek.</p><div>{tablo(sonra)}</div>{inceleme}</html>""")
    for r in L:
        print(f"{r['dosya']:34} {r['adet']} {r['boy']} {r['cm3']:.1f} cm3 {r['malzeme']} {r['doluluk']} | {r['olc'] or 'basılabilir'}")
