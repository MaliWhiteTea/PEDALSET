// 3D görünüm: modeli kurar, pedalları hareket ettirir, tıklanan pedalı bildirir.
// Model eksenleri: x sağa, y ileri, z yukarı (mm).
import * as T from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Kinematik } from './kinematik.js';

const RAD = Math.PI / 180;
const GRUPLAR = ['sabit', 'kol', 'on', 'arka', 'yay', 'tpu', 'pim', 'yuz'];
const METAL = /^(mil|civata|bilezik|vida|yuz_vida|pim|am_kapak|am_burc|am_mil|yay|profil|setskur|bacak|on_vida|kutu_vida|kutu_pvida|kutu_profil|kart_vida)/;
const KABLO_RENK = { saglam: 0xff9f1a, kopuk: 0xff2f2f };

export class Sahne3B {
  constructor(kap, model, renkler, { bas, birak }) {
    this.kap = kap;
    this.model = model;
    this.gruplar = {};
    this.kablolar = {};
    this.kapaklar = {}; // Kablo bunların arkasında kalır, kopukluğu kapak gösterir
    this.kinematik = {};
    this.#kur();
    this.#modeliYukle(renkler);
    this.#tiklama(bas, birak);
    this.gorunum('genel');
  }

  #kur() {
    const r = (this.cizici = new T.WebGLRenderer({ antialias: true }));
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    r.toneMapping = T.ACESFilmicToneMapping;
    r.shadowMap.enabled = true;
    this.kap.append(r.domElement);

    const s = (this.sahne = new T.Scene());
    s.background = new T.Color(0x10151b);
    s.fog = new T.Fog(0x10151b, 1100, 2400);
    const p = new T.PMREMGenerator(r);
    s.environment = p.fromScene(new RoomEnvironment(), 0.04).texture;
    s.environmentIntensity = 0.55;

    const ana = new T.DirectionalLight(0xffffff, 3);
    ana.position.set(-260, 520, 300);
    ana.castShadow = true;
    ana.shadow.mapSize.set(2048, 2048);
    Object.assign(ana.shadow.camera, { left: -350, right: 350, top: 350, bottom: -350, near: 100, far: 1200 });
    ana.shadow.bias = -0.0006;
    ana.shadow.normalBias = 0.6;
    const arka = new T.DirectionalLight(0x9cc4ff, 1.1);
    arka.position.set(300, 200, -400);
    s.add(ana, arka);

    this.kok = new T.Group();
    this.kok.rotation.x = -Math.PI / 2;
    s.add(this.kok);

    this.kamera = new T.PerspectiveCamera(30, 1, 5, 5000);
    const k = (this.kontrol = new OrbitControls(this.kamera, r.domElement));
    Object.assign(k, { enableDamping: true, minDistance: 90, maxDistance: 1600, maxPolarAngle: Math.PI * 0.495 });
  }

  #modeliYukle(renkler) {
    const { geo, parca, pedal, sabit } = this.model;
    const sekil = {};
    for (const [ad, [nokta, yuz]] of Object.entries(geo)) {
      const g = new T.BufferGeometry();
      g.setAttribute('position', new T.Float32BufferAttribute(nokta, 3));
      g.setIndex(yuz);
      sekil[ad] = toCreasedNormals(g, 0.55);
    }

    for (const ad in pedal) {
      this.kinematik[ad] = new Kinematik(sabit, pedal[ad]);
      const ana = new T.Group();
      ana.position.x = pedal[ad].x;
      this.gruplar[ad] = { ana };
      for (const g of GRUPLAR) ana.add((this.gruplar[ad][g] = new T.Group()));
      this.kok.add(ana);
    }
    const ortak = new T.Group();
    this.kok.add(ortak);

    this.ortenler = []; // Yakın planda sensörün önünü kapatan parçalar
    for (const p of parca) {
      const metal = METAL.test(p.k);
      const renk = /^kol_/.test(p.k) ? renkler[p.ped] : p.renk;
      const m = new T.Mesh(sekil[p.g], new T.MeshStandardMaterial({
        color: renk, side: T.DoubleSide, metalness: metal ? 0.85 : 0.05, roughness: metal ? 0.32 : 0.55,
      }));
      m.castShadow = m.receiveShadow = true;
      m.userData.pedal = p.ped in pedal ? p.ped : null;
      if (p.k === 'profil') this.profil = m;
      if (p.k === 'sensor_kapak') (this.kapaklar[p.ped] = m.material).userData.renk = p.renk;
      if (p.k === 'kablo') this.kablolar[p.ped] = m.material;
      if (p.k === 'kulak_sag' || p.k === 'sensor_kapak' || p.k === 'kart') this.ortenler.push(m.material);
      (this.gruplar[p.ped]?.[p.grup] ?? ortak).add(m);
    }

    // Model yere profillerin üstünde basar
    this.kok.updateMatrixWorld(true);
    const alt = new T.Box3().setFromObject(this.profil).min.y;
    const zemin = new T.Mesh(new T.CircleGeometry(2500, 64), new T.MeshStandardMaterial({ color: 0x28313c, roughness: 0.95, envMapIntensity: 0.4 }));
    zemin.rotation.x = -Math.PI / 2;
    zemin.position.y = alt - 0.5;
    zemin.receiveShadow = true;
    this.sahne.add(zemin);
  }

  #tiklama(bas, birak) {
    const el = this.cizici.domElement, isin = new T.Raycaster(), fare = new T.Vector2();
    const bul = (e) => {
      const d = el.getBoundingClientRect();
      fare.set(((e.clientX - d.left) / d.width) * 2 - 1, 1 - ((e.clientY - d.top) / d.height) * 2);
      isin.setFromCamera(fare, this.kamera);
      const [ilk] = isin.intersectObject(this.kok, true);
      const o = ilk?.object, g = o && this.gruplar[o.userData.pedal];
      return g && (o.parent === g.yuz || o.parent === g.kol) ? o.userData.pedal : null;
    };
    let tutulan = null;
    // Yakalama evresi: pedala basılırken kamera dönmesin
    el.addEventListener('pointerdown', (e) => {
      if (e.button !== 0 || tutulan || !e.isPrimary) return;
      tutulan = bul(e);
      if (!tutulan) return;
      e.stopImmediatePropagation();
      el.setPointerCapture(e.pointerId);
      bas(tutulan);
    }, true);
    const bitir = () => { if (tutulan) birak(tutulan); tutulan = null; };
    el.addEventListener('pointerup', bitir);
    el.addEventListener('pointercancel', bitir);
    el.addEventListener('pointermove', (e) => { if (!e.buttons) el.style.cursor = bul(e) ? 'pointer' : 'grab'; });
  }

  // ad: 'genel' ya da bir pedalın sensör yakın planı
  gorunum(ad) {
    const yakin = ad in this.gruplar;
    // Model -> dünya ekseni: (x, y, z) -> (x, z, -y)
    const x = yakin ? this.model.pedal[ad].x : 0;
    const oran = this.kap.clientWidth / this.kap.clientHeight;
    const uzak = yakin ? 1 : Math.max(1, 1.45 / oran);
    this.kontrol.target.set(...(yakin ? [x + 19, 45, 58] : [0, 45, -25]));
    this.kamera.position.set(...(yakin ? [x + 190, 130, 270] : [-265 * uzak, 45 + 265 * uzak, -25 + 505 * uzak]));
    for (const m of this.ortenler) {
      Object.assign(m, { transparent: yakin, opacity: yakin ? 0.18 : 1, depthWrite: !yakin, needsUpdate: true });
    }
    for (const a in this.gruplar) this.gruplar[a].ana.visible = !yakin || a === ad;
  }

  // Kamerayı baktığı noktanın çevresinde döndürür (radyan)
  dondur(yatay, dikey) {
    const { target, maxPolarAngle } = this.kontrol;
    const k = new T.Spherical().setFromVector3(this.kamera.position.clone().sub(target));
    k.theta -= yatay;
    k.phi = Math.max(0.05, Math.min(maxPolarAngle, k.phi - dikey));
    this.kamera.position.setFromSpherical(k).add(target);
  }

  pedalGuncelle(ad, konum, kabloKopuk) {
    const h = this.kinematik[ad].hesapla(konum), g = this.gruplar[ad], { MIL } = this.model.sabit;
    const yonlendir = (q, [y, z], [dy, dz]) => {
      q.position.set(0, y, z);
      q.rotation.x = Math.atan2(-dy, dz);
    };
    g.kol.position.set(0, ...MIL);
    g.kol.rotation.x = -h.aci * RAD;
    g.yuz.position.set(0, ...h.yuz.yer);
    g.yuz.rotation.x = -h.yuz.aci * RAD;

    const { on, arka, yon, yayOlcek } = h.amortisor, { YAY_ON } = this.model.sabit;
    yonlendir(g.on, on, yon);
    yonlendir(g.yay, [on[0] + yon[0] * YAY_ON, on[1] + yon[1] * YAY_ON], yon);
    g.yay.scale.z = yayOlcek;
    yonlendir(g.arka, arka, [-yon[0], -yon[1]]);
    g.pim.position.set(0, ...arka);
    if (h.tpu) {
      yonlendir(g.tpu, h.tpu.yer, h.tpu.yon);
      const s = h.tpu.olcek;
      g.tpu.scale.set(1 / Math.sqrt(s), 1 / Math.sqrt(s), s);
    }
    const yan = kabloKopuk && performance.now() % 700 < 400;
    this.kablolar[ad].color.setHex(kabloKopuk ? KABLO_RENK.kopuk : KABLO_RENK.saglam);
    this.kablolar[ad].emissive.setHex(yan ? 0xff2020 : 0);
    const kapak = this.kapaklar[ad];
    kapak.color.set(kabloKopuk ? KABLO_RENK.kopuk : kapak.userData.renk);
    kapak.emissive.setHex(yan ? 0xff2020 : 0);
  }

  // Pedalın üstündeki etiketin ekrandaki yeri
  etiketYeri(ad) {
    const g = this.gruplar[ad];
    if (!g.ana.visible) return null;
    const v = g.yuz.localToWorld(new T.Vector3(0, -20, 75)).project(this.kamera);
    return [((v.x + 1) / 2) * this.kap.clientWidth, ((1 - v.y) / 2) * this.kap.clientHeight];
  }

  ciz() {
    const { clientWidth: w, clientHeight: h } = this.kap, olcu = `${w}x${h}`;
    if (olcu !== this.olcu) {
      this.olcu = olcu;
      this.cizici.setSize(w, h);
      this.kamera.aspect = w / h;
      this.kamera.updateProjectionMatrix();
    }
    this.kontrol.update();
    this.cizici.render(this.sahne, this.kamera);
  }
}
