// Blocktown kit: our own blocky people (big cube heads, square eyes, mitten hands) and town props.
import { T, mat, glow, mesh, box, cyl, grp, canvasTex, texMat } from '../lib.js';
const PI = Math.PI, INK = '#1b1512', faces = new Map();

function drawFace(g, W, eyes, mouth, look) {
  const E = [78, 178], R = (x, y, w, h, c, r = 6) => { g.fillStyle = c; g.beginPath(); g.roundRect(x - w / 2, y - h / 2, w, h, r); g.fill(); };
  const line = (pts, w, c = INK) => { g.strokeStyle = c; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); };
  E.forEach((x, i) => {
    const s = i ? 1 : -1;
    if (eyes === 'closed') line([[x - 20, 112], [x + 20, 112]], 9);
    else if (eyes === 'creepy') { R(x, 108, 58, 58, '#fff', 8); R(x, 108, 14, 14, '#000', 3); }
    else if (eyes === 'wide') { R(x, 106, 56, 62, '#fff', 10); R(x + look * 12, 108, 24, 30, INK); }
    else { R(x + look * 10, 110, 32, 46, INK); R(x + look * 10 - 6, 98, 10, 12, '#fff', 3); }
    if (eyes === 'sad') line([[x + s * 28, 84], [x - s * 24, 64]], 11);
    else if (eyes === 'wide') line([[x - 24, 58], [x + 24, 58]], 10);
    else if (eyes === 'open') line([[x - 24, 72], [x + 24, 72]], 10);
  });
  if (mouth === 'flat') line([[104, 188], [152, 188]], 9);
  if (mouth === 'smile') line([[92, 178], [108, 194], [148, 194], [164, 178]], 9);
  if (mouth === 'frown') line([[92, 204], [108, 186], [148, 186], [164, 204]], 9);
  if (mouth === 'o') R(128, 190, 36, 42, '#4a1414', 12);
  if (mouth === 'talk') { R(128, 188, 62, 32, '#4a1414', 10); R(128, 178, 48, 9, '#fff', 3); }
  if (mouth === 'grin') { R(128, 190, 196, 50, '#160606', 14); for (let i = 0; i < 9; i++) R(44 + i * 21, 190, 18, 40, '#f6f1df', 3); line([[36, 190], [220, 190]], 4); }
}
function faceMat(eyes, mouth, look) {
  const k = [eyes, mouth, look].join();
  if (!faces.has(k)) faces.set(k, new T.MeshStandardMaterial({ map: canvasTex(256, 256, (g, w) => drawFace(g, w, eyes, mouth, look)), transparent: true, roughness: .5, emissive: eyes === 'creepy' ? 0xffffff : 0, emissiveMap: null, emissiveIntensity: 0 }));
  return faces.get(k);
}

export function blocky(o) {
  const c = { root: new T.Group(), o }, skin = mat(o.skin), shirt = mat(o.shirt), pants = mat(o.pants), sleeve = o.short ? skin : shirt;
  const b = c.body = grp(c.root, 0, .82, 0);
  box(.84, .84, .46, shirt, 0, .42, 0, b, .05);
  if (o.tie) { box(.12, .5, .03, mat(o.tie), 0, .5, .235, b, .01); box(.3, .1, .03, mat(0xffffff), 0, .8, .235, b, .01); }
  if (o.jacket) { box(.26, .8, .03, mat(o.jacket), 0, .42, .228, b, .01); for (const s of [-1, 1]) box(.2, .2, .04, shirt, s * .26, .2, .235, b, .02); }
  if (o.stripe) box(.86, .16, .48, mat(o.stripe), 0, .46, 0, b, .04);
  const limb = (x, y, w, d, len, m, end) => { const l = grp(b, x, y, 0); box(w, len, d, m, 0, -len / 2 + .06, 0, l, .05); end(l, -len + .06); return l; };
  const hand = (l, y) => { box(.25, .2, .27, skin, 0, y - .04, 0, l, .06); };
  const foot = (l, y) => { box(.38, .14, .5, mat(o.shoes || 0x2b2b30), 0, y + .05, .05, l, .04); };
  c.aL = limb(.56, .76, .25, .27, .62, sleeve, hand); c.aR = limb(-.56, .76, .25, .27, .62, sleeve, hand);
  if (o.short) for (const a of [c.aL, c.aR]) box(.27, .24, .29, shirt, 0, -.05, 0, a, .04);
  c.lL = limb(.21, 0, .38, .4, .82, pants, foot); c.lR = limb(-.21, 0, .38, .4, .82, pants, foot);
  const h = c.head = grp(b, 0, .86, 0); box(.76, .7, .68, skin, 0, .36, 0, h, .09);
  c.face = mesh(new T.PlaneGeometry(.68, .64), faceMat('open', 'flat', 0), 0, .33, .346, h); c.face.castShadow = false;
  const hc = mat(o.hair || 0x4a2c1a);
  if (o.beanie) { const m = mat(o.beanie); box(.82, .3, .74, m, 0, .66, 0, h, .09); box(.86, .13, .78, mat(o.cuff || o.beanie), 0, .54, 0, h, .04); box(.16, .16, .16, mat(o.cuff || o.beanie), 0, .87, 0, h, .05); }
  else if (o.bald) for (const s of [-1, 1]) box(.06, .2, .2, hc, s * .39, .34, -.22, h, .02);
  else { box(.82, .2, .74, hc, 0, .69, -.01, h, .06); box(.82, .5, .16, hc, 0, .46, -.31, h, .05); for (const s of [-1, 1]) box(.07, .26, .4, hc, s * .39, .5, -.08, h, .02); if (o.messy) for (const [x, z, r] of [[-.22, .2, .3], [.05, .26, -.2], [.26, .16, .4], [0, -.1, .1]]) box(.24, .18, .22, hc, x, .8, z, h, .04).rotation.z = r; else box(.5, .1, .12, hc, -.12, .63, .33, h, .03); }
  if (o.beard) { box(.72, .1, .06, hc, 0, .04, .33, h, .03); for (const s of [-1, 1]) box(.09, .3, .06, hc, s * .33, .14, .33, h, .03); }
  if (o.stache) box(.3, .07, .05, hc, 0, .2, .36, h, .02);
  c.tears = [-1, 1].flatMap(s => [0, 1, 2].map(i => { const d = box(.045, .08, .03, mat(0x7fd0ff, { roughness: .1, emissive: 0x2f7fb0, emissiveIntensity: .7 }), 0, 0, 0, h, .012); d.userData = { s, i }; return d; }));
  c.root.scale.setScalar(o.scale || 1); return c;
}
// arms: [pitch (minus = forward/up), spread, twist]; legs: pitch
export function set(c, x, y, z, ry, { eyes = 'open', mouth = 'flat', look = 0, aL = [0, .06], aR = [0, .06], lL = 0, lR = 0, head = [0, 0, 0], lean = [0, 0, 0], cry = null } = {}) {
  c.root.visible = true; c.root.position.set(x, y, z); c.root.rotation.set(0, ry, 0);
  c.face.material = faceMat(eyes, mouth, look);
  c.aL.rotation.set(aL[0], aL[2] || 0, aL[1]); c.aR.rotation.set(aR[0], -(aR[2] || 0), -aR[1]); c.lL.rotation.x = lL; c.lR.rotation.x = lR;
  c.head.rotation.set(...head); c.body.rotation.set(...lean);
  for (const d of c.tears) { d.visible = cry !== null; if (d.visible) { const k = (cry * 1.1 + d.userData.i / 3 + (d.userData.s > 0 ? .17 : 0)) % 1; d.position.set(d.userData.s * .15, .33 - k * .34, .36); } }
}

export function tree(p, x, z, s = 1) { const g = grp(p, x, 0, z); g.scale.setScalar(s); box(.4, 1.6, .4, 0x6b4427, 0, .8, 0, g, .03); box(2, 1.3, 2, 0x3f8f45, 0, 2.2, 0, g, .1); box(1.3, .9, 1.3, 0x4fa653, .1, 3.2, 0, g, .1); return g; }
export function house(p, x, z, wall, roof, o = {}) {
  const g = grp(p, x, 0, z); box(6, 4.4, 5, wall, 0, 2.2, 0, g, .04);
  for (let i = 0; i < 4; i++) box(6.8 - i * 1.6, .55, 5.6, roof, 0, 4.6 + i * .52, 0, g, .05);
  const win = (wx, wy) => { box(1.3, 1.3, .1, 0xf6f1e4, wx, wy, 2.52, g, .02); const w = box(1.05, 1.05, .12, o.lit ? glow(0xffc763, .9) : mat(0x26364d, { roughness: .2 }), wx, wy, 2.53, g, 0); box(1.05, .07, .14, 0xf6f1e4, wx, wy, 2.54, g, 0); box(.07, 1.05, .14, 0xf6f1e4, wx, wy, 2.54, g, 0); return w; };
  g.wins = [win(-1.8, 1.5), win(-1.8, 3.4), win(1.8, 3.4)];
  box(1.5, 2.5, .1, 0xf6f1e4, 1.2, 1.25, 2.52, g, .02); if (o.open) box(1.2, 2.2, .12, 0x0d0b10, 1.2, 1.15, 2.53, g, 0);
  const d = g.door = grp(g, .6, 1.15, 2.6); box(1.2, 2.2, .1, o.door || 0x8c3b2e, .6, 0, 0, d, .03); box(.1, .1, .1, 0xf2c230, 1.05, 0, .08, d, .02);
  box(2, .2, 1.2, 0xb9b4a8, 1.2, .1, 3.1, g, .03); return g;
}
export function lampPost(p, x, z) {
  const g = grp(p, x, 0, z); box(.5, .3, .5, 0x2a2d35, 0, .15, 0, g, .04); box(.18, 5, .18, 0x2a2d35, 0, 2.6, 0, g, .03); box(.18, .18, 1.5, 0x2a2d35, 0, 5.1, .65, g, .03); box(.55, .2, .7, 0x2a2d35, 0, 5.02, 1.2, g, .04);
  const bulb = g.bulb = box(.42, .08, .55, glow(0xffdf9a, 3), 0, 4.9, 1.2, g, .02); bulb.castShadow = false;
  const m = new T.MeshBasicMaterial({ color: 0xffd58a, transparent: true, opacity: .085, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
  g.cone = mesh(new T.CylinderGeometry(.25, 2.3, 4.85, 28, 1, true), m, 0, 2.45, 1.2, g); g.cone.castShadow = g.cone.receiveShadow = false; return g;
}
export function toaster(p) {
  const g = grp(p), m = mat(0xcfd6dd, { metalness: .5, roughness: .3 }); box(.62, .42, .36, m, 0, .23, 0, g, .07); box(.64, .06, .38, 0x33363d, 0, .04, 0, g, .02); for (const z of [-.08, .08]) box(.46, .02, .07, 0x111111, 0, .44, z, g, 0); box(.05, .06, .1, 0x33363d, .34, .3, 0, g, .01);
  g.toast = [-.08, .08].map(z => { const t = grp(g, 0, .42, z); box(.36, .34, .05, 0xd9963f, 0, 0, 0, t, .02); box(.28, .26, .055, 0xf0c67c, 0, 0, 0, t, .02); return t; }); return g;
}
export const label = (draw, w, h, W, H, x, y, z, p, o) => { const m = mesh(new T.PlaneGeometry(w, h), texMat(canvasTex(W, H, draw), o), x, y, z, p); m.castShadow = false; return m; };
export { T, mat, glow, mesh, box, cyl, grp, canvasTex, texMat, PI };
