/* C-Ring reels — 3D Sulawesi map engine.
   Visual language adapted from the /map-route skill of claude-animation-skills (MIT, (c) 2026 Artem Novitckii):
   white blocks + soft shadows on #eef0f1, a route ribbon with a white edge that draws itself, a pulsing head,
   a camera that rides behind the head, a red pin that drops with one bounce, an ETA card and a destination card. */
import * as THREE from "three";
export const W = 1080, H = 1920;
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = (x) => x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
export const easeOut3 = (x) => 1 - Math.pow(1 - x, 3);
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
let seed = 11; export const rnd = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

/* geo projection: 10 units per degree, north = -z */
const LON0 = 121.5, LAT0 = -1.8, S = 10;
export const P = (lat, lon) => [(lon - LON0) * S, -(lat - LAT0) * S];

export const ACC = 0x2e6bdb, ACC_CSS = '#2e6bdb';
const canvas = document.getElementById('c');
export const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
export const scene = new THREE.Scene();
const BG = 0xeef0f1;
scene.background = new THREE.Color(BG);
scene.fog = new THREE.Fog(BG, 160, 420);
export const camera = new THREE.PerspectiveCamera(30, W / H, 0.5, 900);
scene.add(new THREE.HemisphereLight(0xffffff, 0xcfd3d6, 1.85));
export const sun = new THREE.DirectionalLight(0xffffff, 1.5);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -70, right: 70, top: 70, bottom: -70, near: 1, far: 260 });
sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 3;
scene.add(sun, sun.target);

/* sea */
const sea = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), new THREE.MeshStandardMaterial({ color: 0xd4e6f4, roughness: 1 }));
sea.rotation.x = -Math.PI / 2; sea.receiveShadow = true; scene.add(sea);

/* land: extruded Natural Earth polygons (LAND is [lat,lon] rings) */
const landMat = new THREE.MeshStandardMaterial({ color: 0xf7f7f5, roughness: 1 });
const shoreMat = new THREE.MeshStandardMaterial({ color: 0xe9ece6, roughness: 1 });
const LAND_H = .45;
const rings = LAND.filter(r => r.some(([la, lo]) => lo > 116 && lo < 128.5 && la > -8 && la < 4));
function ringArea(r) { let a = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) a += (r[j][1] - r[i][1]) * (r[j][0] + r[i][0]); return a; }
rings.forEach(r => {
  const shape = new THREE.Shape();
  r.forEach(([la, lo], i) => { const [x, z] = P(la, lo); i ? shape.lineTo(x, -z) : shape.moveTo(x, -z); });
  const g = new THREE.ExtrudeGeometry(shape, { depth: LAND_H, bevelEnabled: true, bevelThickness: .12, bevelSize: .18, bevelSegments: 2, curveSegments: 1 });
  g.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(g, [landMat, shoreMat]); m.castShadow = true; m.receiveShadow = true; scene.add(m);
});
/* point-in-land (for trees / buildings) */
export function onLand(la, lo) { for (const r of rings) { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [yi, xi] = r[i], [yj, xj] = r[j]; if (((yi > la) != (yj > la)) && (lo < (xj - xi) * (la - yi) / (yj - yi) + xi)) c = !c } if (c) return true } return false }
const TOP = LAND_H + .12;

/* PRT inland routes as faint roads */
function ribbon(pts, hw, y, color, opts = {}) {
  const pos = [], idx = []; const n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    pos.push(pts[i][0] - tz * hw, y, pts[i][1] + tx * hw, pts[i][0] + tz * hw, y, pts[i][1] - tx * hw);
    if (i) { const k = (i - 1) * 2; idx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((v, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(idx);
  const mat = opts.basic ? new THREE.MeshBasicMaterial({ color, transparent: !!opts.opacity, opacity: opts.opacity ?? 1, polygonOffset: true, polygonOffsetFactor: -(opts.order || 1), polygonOffsetUnits: -(opts.order || 1) * 4 })
    : new THREE.MeshStandardMaterial({ color, roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 });
  const m = new THREE.Mesh(g, mat); m.renderOrder = opts.order || 1; if (!opts.basic) m.receiveShadow = true; scene.add(m); return m;
}
ROUTES.filter(r => r.t === 'i').forEach(r => { const pts = r.p.map(([la, lo]) => P(la, lo)); if (pts.some(([x, z]) => Math.abs(x) < 60 && Math.abs(z) < 60)) ribbon(pts, .16, TOP + .01, 0xe4e4df) });

/* towns: clusters of white blocks (like the skill's city), trees across the land */
export const TOWNS = { mks: [-5.14, 119.42, 'Makassar', 1.6], mrs: [-5.0, 119.57, 'Maros', .6], pkj: [-4.83, 119.55, 'Pangkajene', .5], bru: [-4.42, 119.62, 'Barru', .5], pre: [-4.01, 119.63, 'Parepare', .9],
  sdr: [-3.92, 119.8, 'Sidrap', .6], pnr: [-3.79, 119.65, 'Pinrang', .6], enr: [-3.56, 119.78, 'Enrekang', .5], mkl: [-3.04, 119.87, 'Rantepao', .6], plp: [-2.99, 120.2, 'Palopo', 1.0],
  msb: [-2.55, 120.33, 'Masamba', .5], wtu: [-2.6, 120.79, 'Wotu', .5], mgk: [-2.3, 120.86, 'Mangkutana', .4], ttn: [-1.77, 120.65, 'Tentena', .6], palu: [-0.9, 119.87, 'Palu', 1.3],
  gto: [0.54, 123.06, 'Gorontalo', 1.0], tdn: [1.3, 124.91, 'Tondano', .5], mdo: [1.48, 124.84, 'Manado', 1.4], kdi: [-3.99, 122.52, 'Kendari', 1.2], klk: [-4.06, 121.6, 'Kolaka', .7],
  siw: [-3.67, 120.39, 'Siwa', .4], skg: [-4.13, 120.03, 'Sengkang', .6], wsp: [-4.35, 119.88, 'Watansoppeng', .5], lwk: [-0.95, 122.79, 'Luwuk', .7], bau: [-5.47, 122.6, 'Bau-Bau', .7], poso: [-1.39, 120.75, 'Poso', .6] };
const boxGeo = new THREE.BoxGeometry(1, 1, 1); boxGeo.translate(0, .5, 0);
const lots = [];
Object.values(TOWNS).forEach(([la, lo, , sz]) => {
  const [cx, cz] = P(la, lo); const n = Math.round(26 * sz * sz + 6);
  for (let i = 0; i < n; i++) {
    const a = rnd() * Math.PI * 2, r = Math.sqrt(rnd()) * (1.2 + 1.4 * sz); const x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
    const ll = [LAT0 - z / S, LON0 + x / S]; if (!onLand(ll[0], ll[1])) continue;
    const w = .28 + rnd() * .3, d = .28 + rnd() * .3, h = (rnd() < .08 ? .9 + rnd() * .7 : .18 + rnd() * .45) * (.6 + .5 * sz);
    lots.push([x, z, w, d, h]);
  }
});
const m4 = new THREE.Matrix4(), col = new THREE.Color();
const bInst = new THREE.InstancedMesh(boxGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .92 }), lots.length);
lots.forEach(([x, z, w, d, h], i) => { m4.makeScale(w, h, d); m4.setPosition(x, TOP, z); bInst.setMatrixAt(i, m4); const g = .955 + rnd() * .045; bInst.setColorAt(i, col.setRGB(g, g, g * 1.003)) });
bInst.castShadow = true; bInst.receiveShadow = true; scene.add(bInst);
const trees = [];
/* trees grow in park-like patches, like the skill's parks */
for (let i = 0; i < 4000 && trees.length < 1300; i++) {
  const la = -6 + rnd() * 8.2, lo = 118.6 + rnd() * 7; if (!onLand(la, lo)) continue;
  const [cx, cz] = P(la, lo); const n = 3 + Math.floor(rnd() * 6);
  for (let j = 0; j < n; j++) { const x = cx + (rnd() - .5) * 2.2, z = cz + (rnd() - .5) * 2.2; if (onLand(LAT0 - z / S, LON0 + x / S)) trees.push([x, z, .13 + rnd() * .12]) }
  i += 8;
}
const tInst = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .85 }), trees.length);
trees.forEach(([x, z, r], i) => { m4.makeScale(r, r * .92, r); m4.setPosition(x, TOP + r * .85, z); tInst.setMatrixAt(i, m4); tInst.setColorAt(i, col.set(rnd() < .5 ? 0x9fd38a : 0x8cc879)) });
tInst.castShadow = true; tInst.receiveShadow = true; scene.add(tInst);

/* ---------- routes ---------- */
export function makeRoute(latlon, color = ACC, opts = {}) {
  const ctrl = latlon.map(([la, lo]) => { const [x, z] = P(la, lo); return new THREE.Vector3(x, 0, z) });
  const curve = new THREE.CatmullRomCurve3(ctrl, false, 'centripetal', .5);
  const len = curve.getLength(); const n = Math.max(60, Math.round(len / .08));
  const pts = curve.getSpacedPoints(n).map(v => [v.x, v.z]);
  const y = opts.sea ? .12 : TOP + .04;
  const hw = opts.hw || .42;
  const edge = ribbon(pts, hw + .2, y, 0xffffff, { basic: true, order: 2 });
  const lineM = ribbon(pts, hw, y + .01, color, { basic: true, order: 3 });
  let dashM = null;
  if (opts.dash) { lineM.visible = false; dashM = dashed(pts, hw, y + .01, color) }
  const N = pts.length;
  const at = (p) => { const f = clamp(p, 0, 1) * (N - 1), i = Math.floor(f), j = Math.min(N - 1, i + 1); return [lerp(pts[i][0], pts[j][0], f - i), lerp(pts[i][1], pts[j][1], f - i)] };
  const disc = (r, c, yy, order, o = 1) => { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 48), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o })); m.rotation.x = -Math.PI / 2; m.position.y = yy; m.renderOrder = order; scene.add(m); return m };
  const sO = disc(.75, color, y + .03, 4), sI = disc(.42, 0xffffff, y + .04, 5); const p0 = at(0); sO.position.x = sI.position.x = p0[0]; sO.position.z = sI.position.z = p0[1];
  const hP = disc(1.2, color, y + .02, 4), hO = disc(.85, 0xffffff, y + .04, 6), hI = disc(.58, color, y + .05, 7);
  const R = { pts, N, at, len, color, edge, line: lineM, dash: dashM, parts: [sO, sI, hP, hO, hI, edge, lineM].concat(dashM ? [dashM] : []),
    set(pr, t, show = 1, head = 1) {
      const k = Math.floor(clamp(pr, 0, 1) * (N - 1));
      edge.geometry.setDrawRange(0, k * 6); lineM.geometry.setDrawRange(0, k * 6); if (dashM) dashM.geometry.setDrawRange(0, Math.floor(clamp(pr, 0, 1) * dashM.userData.q) * 6);
      const hp = at(pr); hO.position.set(hp[0], y + .04, hp[1]); hI.position.set(hp[0], y + .05, hp[1]);
      const ph = (t * 1.6) % 1; hP.position.set(hp[0], y + .02, hp[1]); hP.scale.setScalar(.8 + ph * .9); hP.material.opacity = .35 * (1 - ph);
      const vis = show > 0 && pr > 0; R.parts.forEach(m => m.visible = vis); if (dashM) lineM.visible = false;
      hO.visible = hI.visible = hP.visible = vis && head > 0;
      [edge, lineM, sO, sI].forEach(m => { m.material.transparent = true; m.material.opacity = show }); if (dashM) { dashM.material.transparent = true; dashM.material.opacity = show }
    } };
  R.set(0, 0, 0); return R;
}
function dashed(pts, hw, y, color) {
  const pos = [], idx = []; let q = 0; const seg = 7, gap = 5;
  for (let i = 0; i + seg < pts.length; i += seg + gap) {
    for (let j = i; j < i + seg; j++) {
      const a = pts[j], b = pts[j + 1]; let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l; const base = pos.length / 3;
      pos.push(a[0] - tz * hw, y, a[1] + tx * hw, a[0] + tz * hw, y, a[1] - tx * hw, b[0] - tz * hw, y, b[1] + tx * hw, b[0] + tz * hw, y, b[1] - tx * hw);
      idx.push(base, base + 2, base + 1, base + 1, base + 2, base + 3); q++;
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -12 })); m.renderOrder = 3; m.userData.q = q; scene.add(m); return m;
}
/* moving light pulses along a route (after activation) */
export function pulses(R, t, n = 4, speed = .12) {
  if (!R.pul) { R.pul = []; for (let i = 0; i < 8; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(.42, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffffff })); m.renderOrder = 8; scene.add(m); R.pul.push(m) } }
  R.pul.forEach((m, i) => { m.visible = i < n && t >= 0; if (!m.visible) return; const f = ((t * speed) + i / n) % 1; const p = R.at(f); m.position.set(p[0], TOP + .5, p[1]); });
}
/* destination pin (red, one bounce) */
export function makePin(color = 0xf0483e) {
  const pin = new THREE.Group(); const mat = new THREE.MeshStandardMaterial({ color, roughness: .45 });
  const head = new THREE.Mesh(new THREE.SphereGeometry(.85, 40, 28), mat); head.position.y = 2.25; head.castShadow = true;
  const tg = new THREE.ConeGeometry(.6, 1.7, 40); tg.rotateX(Math.PI); const tip = new THREE.Mesh(tg, mat); tip.position.y = 1.08; tip.castShadow = true;
  const dot = new THREE.Mesh(new THREE.SphereGeometry(.34, 24, 16), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .5 })); dot.position.y = 2.3;
  pin.add(head, tip, dot); scene.add(pin); pin.visible = false;
  pin.drop = (x, z, pt, s = 1) => { let py = 9, vis = pt > 0; if (pt > 0) { if (pt < .28) py = 9 * (1 - Math.pow(pt / .28, 2)); else if (pt < .5) py = 1.1 * Math.sin(Math.PI * (pt - .28) / .22); else py = 0 }
    pin.visible = vis; const sq = pt > .28 && pt < .4 ? 1 - .18 * Math.sin(Math.PI * (pt - .28) / .12) : 1; pin.position.set(x, TOP + py * s, z); pin.scale.set(s / Math.sqrt(sq), s * sq, s / Math.sqrt(sq)) };
  return pin;
}
/* camera rig: target + distance + polar + azimuth (degrees) */
export function rig(tx, tz, dist, pol, az, look = -3) {
  const p = THREE.MathUtils.degToRad(pol), a = THREE.MathUtils.degToRad(az);
  camera.position.set(tx + dist * Math.sin(p) * Math.sin(a), dist * Math.cos(p), tz + dist * Math.sin(p) * Math.cos(a));
  camera.lookAt(tx, 0, tz + look);
  sun.position.set(tx - 30, 60, tz + 22); sun.target.position.set(tx, 0, tz - 4);
  scene.fog.near = dist * 1.1; scene.fog.far = dist * 3.2;
  const s = clamp(dist * .9, 40, 140); Object.assign(sun.shadow.camera, { left: -s, right: s, top: s, bottom: -s }); sun.shadow.camera.updateProjectionMatrix();
}
const v3 = new THREE.Vector3();
export function project(x, y, z) { v3.set(x, y, z).project(camera); return [(v3.x + 1) / 2 * W, (1 - v3.y) / 2 * H, v3.z] }
export function draw() { camera.updateMatrixWorld(); renderer.render(scene, camera) }
export { THREE, TOP };
