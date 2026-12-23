// Building blocks: materials, characters, props. Units are metres, characters face +z.
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { T };
const PI = Math.PI, cache = new Map();
export const mat = (color, o = {}) => {
  const k = color + JSON.stringify(o);
  if (!cache.has(k)) cache.set(k, new T.MeshStandardMaterial({ color, roughness: .75, ...o }));
  return cache.get(k);
};
export const glow = (color, i = 1.5) => mat(color, { emissive: color, emissiveIntensity: i });
const asMat = m => (m && m.isMaterial ? m : mat(m));
export function mesh(geo, m, x = 0, y = 0, z = 0, parent) {
  const o = new T.Mesh(geo, asMat(m)); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true;
  if (parent) parent.add(o); return o;
}
export const box = (w, h, d, m, x, y, z, p, r = .02) => mesh(r ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2.01, h / 2.01, d / 2.01)) : new T.BoxGeometry(w, h, d), m, x, y, z, p);
export const cyl = (r1, r2, h, m, x, y, z, p, n = 24) => mesh(new T.CylinderGeometry(r1, r2, h, n), m, x, y, z, p);
export const ball = (r, m, x, y, z, p, s) => { const o = mesh(new T.SphereGeometry(r, 32, 22), m, x, y, z, p); if (s) o.scale.set(...s); return o; };
export const cone = (r, h, m, x, y, z, p, n = 24) => mesh(new T.ConeGeometry(r, h, n), m, x, y, z, p);
export const cap = (r, h, m, x, y, z, p) => mesh(new T.CapsuleGeometry(r, h, 8, 20), m, x, y, z, p);
export const tube = (pts, r, m, p, n = 40) => mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(a => new T.Vector3(...a))), n, r, 10), m, 0, 0, 0, p);
export const grp = (p, x = 0, y = 0, z = 0) => { const g = new T.Group(); g.position.set(x, y, z); if (p) p.add(g); return g; };

export function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w * 2; c.height = h * 2; const x = c.getContext('2d'); x.scale(2, 2); draw(x, w, h);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(...rep); }
  return t;
}
export const texMat = (t, o = {}) => new T.MeshStandardMaterial({ map: t, roughness: .8, ...o });
export function sign(text, w, h, bg, fg, x, y, z, p, lit = .5, font = 900) {
  const t = canvasTex(1024, Math.round(1024 * h / w), (g, W, H) => {
    g.fillStyle = bg; g.fillRect(0, 0, W, H); g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
    const L = text.split('\n'); let s = H / L.length * .72; g.font = `${font} ${s}px Rubik`;
    s = Math.min(s, s * W * .9 / Math.max(...L.map(l => g.measureText(l).width))); g.font = `${font} ${s}px Rubik`;
    L.forEach((l, i) => g.fillText(l, W / 2, H * (i + .54) / L.length));
  });
  const m = texMat(t, lit ? { emissive: 0xffffff, emissiveMap: t, emissiveIntensity: lit } : {});
  return mesh(new T.PlaneGeometry(w, h), m, x, y, z, p);
}

// ---------- characters ----------
const HX = .25, HY = .30, HZ = .255; // head ellipsoid radii
const surf = (x, y, lift) => HZ * Math.sqrt(Math.max(.02, 1 - (x / HX) ** 2 - (y / HY) ** 2)) + lift;
// flat face part wrapped on the head; fn maps the unit disc to face coordinates
function decal(p, color, fn, lift = .006, tex) {
  const g = new T.RingGeometry(0.0001, 1, 40, 6), a = g.attributes.position;
  for (let i = 0; i < a.count; i++) { const [x, y] = fn(a.getX(i), a.getY(i)); a.setXYZ(i, x, y, surf(x, y, lift)); }
  g.computeVertexNormals();
  const m = new T.Mesh(g, tex || new T.MeshStandardMaterial({ color, roughness: .35, side: T.DoubleSide })); p.add(m); return m;
}
const spiral = canvasTex(256, 256, (g, w) => {
  g.fillStyle = '#fff'; g.fillRect(0, 0, w, w); g.strokeStyle = '#111'; g.lineWidth = 13; g.beginPath();
  for (let a = 0; a < 26; a += .1) g.lineTo(128 + Math.cos(a) * a * 4.7, 128 + Math.sin(a) * a * 4.7); g.stroke();
});
const arc = (p, x, y, w, h, r, m) => tube([-1, -.5, 0, .5, 1].map(k => { const X = x + k * w, Y = y + h * (k * k - .5); return [X, Y, surf(X, Y, .004)]; }), r, m, p, 16);

export function person(o) {
  const c = { root: new T.Group(), o }, skin = new T.MeshStandardMaterial({ color: o.skin, roughness: .6 });
  c.skin = skin; c.skin0 = skin.color.clone(); const k = o.belly || 1;
  const body = c.body = grp(c.root, 0, .80, 0), pants = asMat(o.pants), shirt = c.shirt = asMat(o.shirt).clone();
  // torso
  const prof = [[0, -.06], [.2, -.05], [.27, .02], [.30, .16], [.30, .32], [.27, .48], [.20, .59], [.09, .65], [0, .66]].map(([r, y]) => new T.Vector2(r * (y < .4 ? k : 1), y));
  c.torso = mesh(new T.LatheGeometry(new T.SplineCurve(prof).getPoints(40), 40), shirt, 0, 0, 0, body); c.torso.scale.z = .82;
  mesh(new T.SphereGeometry(.262 * k, 32, 16, 0, PI * 2, PI / 2, PI / 2), pants, 0, .0, 0, body).scale.set(1, .5, .82);
  // limbs
  const limb = (x, y, r, l1, l2, m1, m2) => {
    const u = grp(body, x, y, 0); cap(r, l1, m1, 0, -l1 / 2, 0, u); const e = grp(u, 0, -l1 - .02, 0); cap(r * .92, l2, m2, 0, -l2 / 2, 0, e); return { u, e };
  };
  const arm = s => {
    const a = limb(s * .30, .50, .078, .25, .23, o.long ? shirt : skin, o.long ? shirt : skin);
    if (!o.long) { a.sl = cyl(.098, .125, .2, shirt, 0, -.07, 0, a.u); ball(.1, shirt, 0, .03, 0, a.u); }
    a.hand = grp(a.e, 0, -.30, 0); ball(.082, skin, 0, 0, 0, a.hand, [.85, 1.05, .7]); cap(.024, .05, skin, -s * .055, -.01, .045, a.hand).rotation.x = -.5;
    return a;
  };
  c.aL = arm(1); c.aR = arm(-1);
  const leg = s => {
    const l = limb(s * .135, -.02, .115, .28, .28, pants, pants);
    const f = l.foot = grp(l.e, 0, -.37, .0); box(.17, .11, .3, o.shoes || 0x333333, 0, .0, .06, f, .05); return l;
  };
  c.lL = leg(1); c.lR = leg(-1);
  // head
  const hp = c.neck = grp(body, 0, .60, 0); cyl(.085, .1, .14, skin, 0, .03, 0, hp);
  const h = c.head = grp(hp, 0, .34, 0); ball(1, skin, 0, 0, 0, h, [HX, HY, HZ]);
  ball(.05, skin, HX - .005, -.02, 0, h, [.5, 1, .8]); ball(.05, skin, -HX + .005, -.02, 0, h, [.5, 1, .8]);
  const nose = ball(.042, skin, 0, -.045, HZ + .012, h, [.9, 1.25, 1.1]);
  const hc = asMat(o.hairColor || 0x2b1a12);
  if (o.hair !== 'none') {
    const cut = { mop: 1.28, short: 1.12, pony: 1.2 }[o.hair] || 1.1;
    const hr = c.hair = grp(h); const s = mesh(new T.SphereGeometry(1, 36, 24, 0, PI * 2, 0, cut), hc, 0, .02, -.02, hr); s.scale.set(HX * 1.1, HY * 1.09, HZ * 1.12); s.rotation.x = -.32; s.material = hc.clone(); s.material.side = T.DoubleSide;
    if (o.hair === 'mop') for (let i = 0; i < 9; i++) { const a = -1.2 + i * .3; ball(.075, hc, Math.sin(a) * .2, .2 + .03 * Math.cos(i * 2.1), Math.cos(a) * .17 + .02, hr, [1, .8, 1]); }
    if (o.hair === 'pony') for (const q of [-1, 1]) { ball(.09, hc, q * .3, .08, -.06, hr, [1, 1.5, 1]); ball(.035, 0xff4f8b, q * .255, .15, -.05, hr); }
  }
  if (o.stache) for (const q of [-1, 1]) { const b = cap(.032, .1, hc, q * .058, -.098, HZ - .012, h); b.rotation.set(0, q * .35, q * 1.25); }
  if (o.glasses) for (const q of [-1, 1]) { const g = mesh(new T.TorusGeometry(.066, .009, 10, 28), 0x222222, q * .088, .03, HZ - .0, h); g.rotation.y = q * .3; }
  // santa outfit parts
  const S = c.santaParts = grp(h), red = mat(0xc9151b), wh = mat(0xf7f3ea, { roughness: 1 });
  const hat = grp(S, 0, .13, -.02); hat.rotation.x = -.2; mesh(new T.TorusGeometry(.225, .05, 14, 36), wh, 0, .0, 0, hat).rotation.x = PI / 2;
  const cn = mesh(new T.LatheGeometry([[.22, 0], [.2, .1], [.13, .22], [.07, .3], [.03, .34]].map(a => new T.Vector2(...a)), 28), red, 0, .0, 0, hat);
  cap(.045, .12, red, .07, .33, 0, hat).rotation.z = -2.0; ball(.062, wh, .17, .28, 0, hat); c.hat = hat;
  const bd = c.beard = grp(S); for (const [x, y, r] of [[0, -.24, .1], [.09, -.2, .085], [-.09, -.2, .085], [.165, -.11, .065], [-.165, -.11, .065], [.05, -.32, .07], [-.05, -.32, .07], [0, -.38, .05]]) ball(r, wh, x, y, surf(x * .9, Math.max(y, -.24), -.05), bd);
  const B = c.santaBody = grp(body); mesh(new T.TorusGeometry(.285 * k, .042, 12, 40), wh, 0, -.01, 0, B).rotation.x = PI / 2; B.children[0].scale.y = .84;
  mesh(new T.TorusGeometry(.303 * k, .03, 10, 40), 0x1b1b1b, 0, .14, 0, B).rotation.x = PI / 2; B.children[1].scale.set(1, .83, 1.5); box(.13, .1, .03, mat(0xf2c230, { metalness: .6, roughness: .3 }), 0, .14, .258 * k, B);
  cap(.03, .3, wh, 0, .35, .235 * k, B).rotation.x = -.1;
  // face
  const F = c.F = { eyes: {}, mouths: {} }, blk = 0x17120f;
  for (const n of ['normal', 'spiral', 'wide', 'closed', 'happy', 'side']) F.eyes[n] = grp(h);
  for (const q of [-1, 1]) {
    const X = q * .088, Y = .03;
    decal(F.eyes.normal, blk, (x, y) => [X + x * .024, Y + y * .046]); decal(F.eyes.normal, 0xffffff, (x, y) => [X + .008 + x * .008, Y + .02 + y * .011], .009);
    for (const n of ['wide', 'side']) { decal(F.eyes[n], 0xffffff, (x, y) => [X + x * .066, Y + .01 + y * .075]); const d = n === 'side' ? .03 : 0; decal(F.eyes[n], blk, (x, y) => [X + d + x * .022, Y + .01 + y * .027], .01); }
    const sm = decal(F.eyes.spiral, 0, (x, y) => [X + x * .072, Y + .01 + y * .078], .008, new T.MeshStandardMaterial({ map: spiral.clone(), roughness: .4, side: T.DoubleSide })); sm.material.map.center.set(.5, .5); (F.spin ||= []).push([sm.material.map, q]);
    arc(F.eyes.closed, X, Y, .045, .02, .008, mat(blk)); arc(F.eyes.happy, X, Y, .045, -.035, .009, mat(blk));
  }
  F.brows = [-1, 1].map(q => { const b = cap(.017, .075, o.browColor || hc, q * .088, .135, surf(.088, .135, .0), h); b.rotation.order = 'YXZ'; b.userData.q = q; return b; });
  const my = -.155, half = (s, w, hh) => (x, y) => [x * w, my + (s * y > 0 ? 0 : y * hh)];
  const M = (n, f) => { F.mouths[n] = grp(h); f(F.mouths[n]); };
  M('flat', g => arc(g, 0, my, .05, .0, .007, mat(blk))); M('smile', g => arc(g, 0, my, .075, .04, .008, mat(blk))); M('sad', g => arc(g, 0, my, .06, -.04, .008, mat(blk)));
  M('grin', g => { decal(g, 0x5a1016, half(1, .09, .085)); decal(g, 0xffffff, (x, y) => [x * .08, my - .012 + y * .012], .01); });
  M('o', g => decal(g, 0x3a0b10, (x, y) => [x * .035, my + y * .05])); M('scream', g => { decal(g, 0x3a0b10, (x, y) => [x * .062, my - .015 + y * .085]); decal(g, 0xd9525e, (x, y) => [x * .038, my - .06 + y * .03], .009); });
  M('wail', g => decal(g, 0x3a0b10, half(-1, .08, .07)));
  F.soot = grp(h); for (const [x, y, r] of [[.13, -.06, .05], [-.12, .1, .06], [-.1, -.1, .035], [.05, .17, .05], [.02, -.23, .03]]) decal(F.soot, 0x1d1a18, (a, b) => [x + a * r, y + b * r * .7 * (1 + .25 * Math.sin(a * 9))], .004);
  F.tears = grp(h); for (const q of [-1, 1]) for (let i = 0; i < 3; i++) ball(.02, mat(0x6fc6ff, { roughness: .1 }), q * .1, 0, 0, F.tears, [1, 1.5, .8]);
  c.root.scale.setScalar(o.scale || 1);
  if (o.headScale) h.scale.setScalar(o.headScale);
  reset(c); return c;
}
export function face(c, eyes, mouth, brow = 0, lift = 0) {
  for (const n in c.F.eyes) c.F.eyes[n].visible = n === eyes; for (const n in c.F.mouths) c.F.mouths[n].visible = n === mouth;
  for (const b of c.F.brows) { const q = b.userData.q; b.position.y = .135 + lift; b.rotation.set(0, q * .33, PI / 2 + q * brow); }
}
// arms: [pitch (minus = forward/up), spread, elbow]; legs: [pitch, knee]
export function pose(c, p = {}) {
  const A = (a, v = [0, .12, .1], s) => { a.u.rotation.set(v[0], 0, s * v[1]); a.e.rotation.set(-(v[2] || 0), 0, s * -(v[3] || 0)); };
  const L = (l, v = [0, 0]) => { l.u.rotation.set(v[0], 0, v[2] || 0); l.e.rotation.set(v[1], 0, 0); };
  A(c.aL, p.aL, 1); A(c.aR, p.aR, -1); L(c.lL, p.lL); L(c.lR, p.lR);
  c.body.rotation.set(...(p.lean || [0, 0, 0])); c.neck.rotation.set(...(p.head || [0, 0, 0])); c.body.position.y = .8 + (p.y || 0);
}
export function reset(c) {
  c.root.visible = false; c.root.position.set(0, 0, 0); c.root.rotation.set(0, 0, 0); c.root.scale.setScalar(c.o.scale || 1);
  pose(c); face(c, 'normal', 'flat'); c.F.soot.visible = c.F.tears.visible = false; c.skin.color.copy(c.skin0); santa(c, false);
}
export function santa(c, on, hatOnly) {
  c.santaParts.visible = on; c.beard.visible = on && !hatOnly; c.santaBody.visible = on && !hatOnly;
  c.shirt.color.set(on && !hatOnly ? 0xc9151b : 0xffffff); c.shirt.map = on && !hatOnly ? null : c.o.map || null; if (!(on && !hatOnly) && !c.o.map) c.shirt.color.copy(asMat(c.o.shirt).color); c.shirt.needsUpdate = true;
}
export function anim(c, t) { // spinning drunk eyes, falling tears
  for (const [m, q] of c.F.spin) m.rotation = t * 5 * q;
  c.F.tears.children.forEach((d, i) => { const k = (t * 1.6 + (i % 3) / 3) % 1, x = (i < 3 ? -1 : 1) * (.1 + k * .05), y = -.02 - k * .24; d.position.set(x, y, surf(Math.min(.2, Math.abs(x)), y, .01)); });
}
export function put(c, x, y, z, ry = 0) { c.root.visible = true; c.root.position.set(x, y, z); c.root.rotation.set(0, ry, 0); return c; }

// ---------- giraffe ----------
export function giraffe() {
  const patch = canvasTex(512, 512, (g, w) => {
    g.fillStyle = '#f0cf87'; g.fillRect(0, 0, w, w); g.fillStyle = '#a8602a'; let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) { const x = (i + .5 + (j % 2) * .5) * w / 6 % w, y = (j + .5) * w / 6; g.beginPath(); for (let a = 0; a < 7; a++) { const q = a / 7 * 6.283, R = 33 + r() * 9; g.lineTo(x + Math.cos(q) * R, y + Math.sin(q) * R); } g.fill(); }
  });
  const M = (a, b) => { const t = patch.clone(); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(a, b); return texMat(t); };
  const g = { root: new T.Group() }, plain = mat(0xf0cf87), dk = mat(0x4a2b18), b = g.body = grp(g.root, 0, 1.55, 0);
  const bd = mesh(new T.SphereGeometry(1, 36, 24), M(3, 2), 0, 0, 0, b); bd.scale.set(.48, .52, .92);
  g.legs = [[.25, .55], [-.25, .55], [.25, -.55], [-.25, -.55]].map(([x, z]) => { const l = grp(b, x, -.15, z); cyl(.13, .085, 1.25, M(1, 2), 0, -.65, 0, l); cyl(.1, .12, .16, dk, 0, -1.32, 0, l); return l; });
  tube([[0, .25, -.85], [0, .1, -1.05], [0, -.35, -1.08]], .03, plain, b); ball(.07, dk, 0, -.42, -1.08, b, [1, 1.6, 1]);
  const n = g.neck = grp(b, 0, .2, .62); cyl(.15, .27, 1.7, M(1.5, 3), 0, .8, 0, n);
  for (let i = 0; i < 9; i++) ball(.075, dk, 0, .15 + i * .18, -.24 + i * .013, n, [.45, 1.2, .8]);
  const h = g.head = grp(n, 0, 1.72, .02); ball(.24, plain, 0, .05, .04, h, [.95, 1, 1.05]); const mz = g.muzzle = grp(h, 0, -.05, .3); cap(.145, .17, 0xf7e3b5, 0, 0, 0, mz).rotation.x = PI / 2;
  g.jaw = ball(.12, 0xe8c88d, 0, -.1, .03, mz, [1, .5, 1.5]);
  for (const q of [-1, 1]) {
    ball(.022, dk, q * .06, .05, .21, mz); cyl(.022, .028, .2, plain, q * .1, .34, -.02, h); ball(.05, dk, q * .1, .45, -.02, h);
    ball(.1, plain, q * .29, .14, -.06, h, [1.3, .55, .35]); ball(.088, mat(0xffffff, { roughness: .2 }), q * .15, .14, .17, h); ball(.05, mat(0x17120f, { roughness: .2 }), q * .17, .135, .235, h); ball(.014, 0xffffff, q * .175, .16, .28, h);
    const l = mesh(new T.SphereGeometry(.096, 20, 12, 0, PI * 2, 0, PI / 2.6), 0xd9b26a, q * .15, .14, .17, h); l.rotation.x = .5;
  }
  g.root.visible = false; return g;
}
export function cart(color, p) { // simple car, nose to +z
  const c = grp(p), m = mat(color, { roughness: .35, metalness: .1 }), gl = mat(0x16202c, { roughness: .15 });
  box(1.7, .62, 3.9, m, 0, .62, 0, c, .16); box(1.5, .6, 2.1, gl, 0, 1.16, -.2, c, .2); box(1.42, .1, 1.9, m, 0, 1.47, -.2, c, .05);
  for (const x of [-.8, .8]) for (const z of [-1.2, 1.2]) { const w = cyl(.36, .36, .24, 0x1a1a1a, x, .36, z, c); w.rotation.z = PI / 2; const r = cyl(.18, .18, .26, 0xb9bec4, x, .36, z, c); r.rotation.z = PI / 2; }
  for (const x of [-.6, .6]) { box(.32, .15, .06, glow(0xfff2c0, 1.6), x, .72, 1.95, c); box(.32, .13, .06, glow(0xff2a1a, 1), x, .74, -1.95, c); }
  return c;
}
