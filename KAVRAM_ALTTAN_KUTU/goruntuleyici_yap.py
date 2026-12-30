"""parcalar.json -> alttan_kutu.html (tek dosya, internetsiz açılır).

three.js kodu, kurulu OCP Viewer paketindeki three-cad-viewer dosyasından gömülür (MIT).
Çalıştırma:  ~/.local/share/build123d/bin/python goruntuleyici_yap.py
"""
import os
import re

import ocp_viewer

BURASI = os.path.dirname(os.path.abspath(__file__))
js = os.path.join(os.path.dirname(ocp_viewer.__file__), "server/static/js")
kod = open(os.path.join(js, "three-cad-viewer.esm.js"), encoding="utf-8").read()
lisans = open(os.path.join(js, "three-cad-viewer.LICENSE"), encoding="utf-8").read()
kod = re.sub(r"export \{[^}]*\};?\s*(//# sourceMappingURL.*)?\s*$", "", kod)
assert "\nexport " not in kod
kod = kod.replace("</script", "<\\/script")
sablon = open(os.path.join(BURASI, "goruntuleyici_sablon.html"), encoding="utf-8").read()
veri = open(os.path.join(BURASI, "parcalar.json"), encoding="utf-8").read()
cikti = (sablon.replace("/*LISANS*/", "/* three-cad-viewer + three.js, MIT\n" + lisans.replace("*/", "* /") + "*/")
         .replace("/*KUTUPHANE*/", kod).replace("/*VERI*/", veri))
open(os.path.join(BURASI, "alttan_kutu.html"), "w", encoding="utf-8").write(cikti)
print("alttan_kutu.html", len(cikti) // 1024, "KB")
