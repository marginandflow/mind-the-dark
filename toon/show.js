// Shared cast, props and helpers. The shots of an episode live in episodes/<id>.js (copied to <workdir>/out/shots.js).
import { T, mat, glow, mesh, box, cyl, ball, cone, cap, tube, grp, canvasTex, texMat, sign, person, giraffe, pose, face, put, santa, anim, reset, cart } from './lib.js';
import * as S from './sets.js';
export const PI = Math.PI, { sin, cos, min, max, abs } = Math, cl = (x, a = 0, b = 1) => min(b, max(a, x)), ez = x => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k, back = x => { x = cl(x) - 1; return 1 + 2.7 * x * x * x + 1.7 * x * x; };
export const sets = {}; const mk = { street: S.street, roof: S.roof, living: S.living, drive: S.drive, kitchen: S.kitchen, garden: S.garden };
export let actors, world, A; export const P = {}; // P: props by name
const knit = canvasTex(256, 256, (g, w) => { g.fillStyle = '#fff'; g.fillRect(0, 0, w, w); g.fillStyle = '#7d3fc4'; g.fillRect(0, 0, w, w); g.fillStyle = '#ffd23a'; for (const y of [96, 150]) for (let i = 0; i < 16; i++) { g.beginPath(); g.moveTo(i * 16, y); g.lineTo(i * 16 + 8, y - 14); g.lineTo(i * 16 + 16, y); g.lineTo(i * 16 + 8, y + 14); g.fill(); } g.fillStyle = '#fff'; g.fillRect(0, 118, w, 6); });
const plaid = canvasTex(256, 256, (g, w) => { g.fillStyle = '#7fb4e6'; g.fillRect(0, 0, w, w); g.globalAlpha = .45; g.fillStyle = '#2b5fa8'; for (let i = 0; i < 6; i++) { g.fillRect(i * 43, 0, 16, w); g.fillRect(0, i * 43, w, 16); } });
const dots = canvasTex(256, 256, (g, w) => { g.fillStyle = '#ff9ac1'; g.fillRect(0, 0, w, w); g.fillStyle = '#fff'; for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.beginPath(); g.arc(i * 32 + (j % 2) * 16, j * 32 + 8, 6, 0, 7); g.fill(); } });
export function build(scene, ep) {
  world = scene; const C = (o) => { const c = person(o); scene.add(c.root); return c; };
  const YOU = C({ skin: 0xf0b48c, shirt: new T.MeshStandardMaterial({ map: knit, roughness: .95 }), map: knit, long: true, pants: 0x3d4a5c, shoes: 0xf4f4f4, hair: 'mop', hairColor: 0xb5491f });
  const BRO = C({ skin: 0xe2a07a, shirt: 0x2fa866, long: true, pants: 0xb8322c, shoes: 0x1a1a1a, hair: 'short', hairColor: 0x20160f, stache: true, belly: 1.28 });
  const GIRL = C({ skin: 0xf6c6a4, shirt: new T.MeshStandardMaterial({ map: dots, roughness: .95 }), map: dots, long: true, pants: 0xff9ac1, shoes: 0xffffff, hair: 'pony', hairColor: 0xe0a83a, scale: .62, headScale: 1.35 });
  const DAD = C({ skin: 0xd89a72, shirt: new T.MeshStandardMaterial({ map: plaid, roughness: .95 }), map: plaid, long: true, pants: 0x7fb4e6, shoes: 0x8a5a32, hair: 'none', browColor: 0x4a3524, glasses: true, belly: 1.15, scale: 1.06 });
  const COP = C({ skin: 0x8a5a3c, shirt: 0x24407f, long: true, pants: 0x1a2748, shoes: 0x111111, hair: 'short', hairColor: 0x15100c, stache: true, scale: 1.05 });
  const CASH = C({ skin: 0xf0c09a, shirt: 0xe0541e, pants: 0x333333, hair: 'pony', hairColor: 0x3a2214 });
  { const h = grp(COP.head, 0, .2, 0); cyl(.3, .25, .13, 0x1a2748, 0, .1, 0, h); cyl(.255, .255, .08, 0x111111, 0, .02, 0, h); const v = cyl(.2, .2, .02, 0x111111, 0, -.01, .2, h); v.scale.z = .7; ball(.04, mat(0xf2c230, { metalness: .6, roughness: .3 }), 0, .1, .28, h, [1, 1, .4]); COP.cap = h; ball(.045, mat(0xf2c230, { metalness: .6, roughness: .3 }), .13, .42, .235, COP.body, [1, 1, .4]); }
  { const h = grp(CASH.head, 0, .16, 0); cyl(.26, .27, .14, 0xe0541e, 0, .1, 0, h); const v = cyl(.2, .2, .025, 0xe0541e, 0, .05, .2, h); v.scale.z = .8; }
  CASH.lL.u.visible = CASH.lR.u.visible = false; const GIR = giraffe(); scene.add(GIR.root); actors = { YOU, BRO, GIRL, DAD, COP, CASH, GIR };
  for (const c of [YOU, BRO, GIRL, DAD, COP]) for (const a of [c.aL, c.aR]) a.hand.userData.x = 1;
  const pr = (n, f) => { P[n] = new T.Group(); scene.add(P[n]); f(P[n]); };
  pr('bat', g => cyl(.055, .03, .95, 0xc98a45, 0, .35, 0, g)); pr('bottle', g => { const m = mat(0x2f7a3a, { roughness: .15 }); cyl(.06, .06, .24, m, 0, 0, 0, g); cyl(.022, .05, .1, m, 0, .17, 0, g); cyl(.022, .022, .07, m, 0, .24, 0, g); box(.1, .1, .125, 0xf7f3ea, 0, 0, 0, g, .01); });
  pr('pan', g => { cyl(.23, .19, .05, mat(0x1c1c20, { roughness: .4 }), 0, 0, 0, g); cyl(.02, .025, .34, 0x3a2416, 0, .02, .38, g).rotation.x = PI / 2; }); pr('cake', g => cyl(.17, .17, .03, 0xe3a552, 0, 0, 0, g));
  pr('phone', g => { box(.95, 1.9, .08, 0x15151a, 0, 0, 0, g, .1); const t = canvasTex(540, 1100, (c, w, h) => { c.fillStyle = '#f4f6fb'; c.fillRect(0, 0, w, h); c.fillStyle = '#1b2a6b'; c.fillRect(0, 0, w, 270); c.fillStyle = '#fff'; c.font = '700 40px Rubik'; c.fillText('BALANCE', 40, 100); c.font = '900 92px Rubik'; c.fillText('$3.12', 40, 205); [['GIRAFFE x1', '-$19,000', '#e02020'], ['NUGGETS x99', '-$84.90', '#222'], ['KEBAB', '-$9.00', '#222'], ['BEER', '-$61.00', '#222']].forEach(([a, b, k], i) => { c.fillStyle = i ? '#fff' : '#ffe1e1'; c.fillRect(24, 310 + i * 185, w - 48, 160); c.fillStyle = k; c.font = '900 46px Rubik'; c.fillText(a, 50, 378 + i * 185); c.font = '900 58px Rubik'; c.fillText(b, 50, 445 + i * 185); }); }); mesh(new T.PlaneGeometry(.87, 1.8), new T.MeshBasicMaterial({ map: t, toneMapped: false }), 0, 0, .045, g); });
  pr('teddy', g => { const m = mat(0xa8713f, { roughness: 1 }); ball(.13, m, 0, 0, 0, g, [1, 1.2, .9]); ball(.11, m, 0, .2, 0, g); for (const q of [-1, 1]) { ball(.045, m, q * .08, .29, 0, g); ball(.05, m, q * .13, .04, .03, g); ball(.055, m, q * .08, -.14, .05, g); ball(.013, 0x111111, q * .04, .22, .1, g); } });
  pr('nug', g => { for (let i = 0; i < 70; i++) ball(.075 + S.rnd() * .03, mat([0xd9963f, 0xc98235, 0xe2a653][i % 3], { roughness: 1 }), 0, 0, 0, g, [1.2, .7, 1]).userData = { a: S.rnd() * 6.28, r: .5 + S.rnd() * 1.1, s: S.rnd(), h: .9 + S.rnd() }; });
  pr('police', g => { const c = cart(0xf2f4f8, g); box(1.74, .3, 1.5, 0x15225a, 0, .62, 0, c, .05); g.r = box(.5, .16, .3, glow(0xff2030, 3).clone(), -.32, 1.6, -.2, c); g.b = box(.5, .16, .3, glow(0x2050ff, 3).clone(), .32, 1.6, -.2, c); g.lr = new T.PointLight(0xff2030, 30, 14, 1.5); g.lb = new T.PointLight(0x2050ff, 40, 14, 1.5); g.lr.position.set(-1, 2.2, 0); g.lb.position.set(1, 2.2, 0); g.add(g.lr, g.lb); });
  pr('puff', g => { for (let i = 0; i < 16; i++) ball(.22, new T.MeshStandardMaterial({ color: 0xffffff, roughness: 1 }), 0, 0, 0, g).castShadow = false; });
  pr('fly', g => { for (let i = 0; i < 16; i++) S.cookie(g, 0, 0, 0); }); pr('moonhat', g => { const h = COP.cap.clone(); h.position.set(0, 0, 0); g.add(h); });
  pr('spark', g => { for (let i = 0; i < 12; i++) mesh(new T.OctahedronGeometry(.09), glow(0xffd84a, 2.4), 0, 0, 0, g).scale.z = .4; }); pr('hatG', g => { const h = BRO.hat.clone(true); h.position.set(0, 0, 0); h.rotation.set(0, 0, 0); g.add(h); }); pr('bolt', g => { for (let i = 0; i < 8; i++) box(.06, .42, .06, glow(0xff3b30, .7), 0, 0, 0, g); });
  Object.assign(mk, ep.places); if (ep.build) ep.build({ C, pr, actors });
}
export const hold = (n, c, side, o = {}) => { const a = side > 0 ? c.aL : c.aR, g = P[n]; g.visible = true; world.updateMatrixWorld(true); a.hand.add(g); g.position.set(...(o.p || [0, 0, 0])); g.rotation.set(...(o.r || [0, 0, 0])); g.scale.setScalar(o.s || 1); };
export const at = (n, x, y, z, ry = 0) => { const g = P[n]; g.visible = true; world.add(g); g.position.set(x, y, z); g.rotation.set(0, ry, 0); g.scale.setScalar(1); return g; };
export const puff = (x, y, z, k, col = 0xffffff, s = 1) => { const g = at('puff', x, y, z); g.children.forEach((b, i) => { const a = i * 2.4, r = (.2 + .9 * k) * s * (.6 + (i % 4) * .15); b.position.set(cos(a) * r, (.1 + (i % 5) * .13) * s * (1 + k), sin(a) * r * .7); b.scale.setScalar(Math.max(.001, s * 1.15 * (1 + (i % 3) * .35) * Math.sin(Math.PI * Math.min(1, .3 + k * .7)))); b.material.color.set(col); }); };
export const DR = (c, on = 1) => { c.skin.color.copy(c.skin0).lerp(new T.Color(0x93b04a), .38 * on); };
export const UP = [-.2, 2.6, .2], HUG = [-1.45, -.12, .75], HIP = [.35, .75, 1.3, 1.2];
export const cam = (p, l, f = 38, roll = 0) => ({ p, l, f, roll });
export const gwalk = (t, s = 6) => actors.GIR.legs.forEach((l, i) => l.rotation.x = .35 * sin(t * s + (i % 3 ? PI : 0)));
export const gir = (x, y, z, ry, neck = 0, head = 0, s = 1) => { const g = actors.GIR; g.root.visible = true; g.root.position.set(x, y, z); g.root.rotation.set(0, ry, 0); g.root.scale.setScalar(s); g.neck.rotation.set(neck, 0, 0); g.head.rotation.set(head, 0, 0); g.jaw.position.y = -.1; g.legs.forEach(l => l.rotation.x = 0); return g; };
export const chew = t => { actors.GIR.jaw.position.y = -.12 - .035 * sin(t * 16); actors.GIR.jaw.position.x = .04 * sin(t * 16); };
export const sit = (c, x, y, z, ry) => { put(c, x, y, z, ry); };
export const ride = (t, hats = true) => { // the three of them on the giraffe's back, in giraffe space
  const g = actors.GIR.root, L = [[actors.BRO, .18], [actors.YOU, -.32], [actors.DAD, -.8]]; g.updateMatrixWorld(true);
  L.forEach(([c, z], i) => { const v = new T.Vector3(0, 1.38 + .03 * sin(t * 14 + i), z).applyMatrix4(g.matrixWorld); put(c, v.x, v.y, v.z, g.rotation.y); const lg = s => [-.75, .9, s * .55]; pose(c, { lL: lg(1), lR: lg(-1), aL: i ? [-1.2, .1, .3] : [0, 2.5 + .2 * sin(t * 12), .1], aR: i ? [-1.2, .1, .3] : [0, 2.5 - .2 * sin(t * 12), .1], head: [0, 0, .1 * sin(t * 9 + i)] }); c.root.position.y -= .35; });
  santa(actors.BRO, true); santa(actors.DAD, true, true); santa(actors.YOU, true, true);
};
export const cop = (t) => { const p = P.police, k = sin(t * 20) > 0; p.lr.intensity = k ? 40 : 0; p.lb.intensity = k ? 0 : 55; p.r.material.emissiveIntensity = k ? 4 : .3; p.b.material.emissiveIntensity = k ? .3 : 4; };

export function show(ep, name, u, t, T0) {
  A = actors; for (const k in A) if (k !== 'GIR') { reset(A[k]); A[k].head.scale.setScalar(A[k].o.headScale || 1); } A.GIR.root.visible = false; A.COP.cap.visible = true; for (const k in P) P[k].visible = false;
  const [set, fn] = ep.shots[name]; if (!sets[set]) { sets[set] = mk[set](); world.add(sets[set]); }
  for (const k in sets) sets[k].visible = k === set; const s = sets[set]; if (s.tree) s.tree.scale.setScalar(1.25); if (s.cookies) s.cookies.forEach(c => c.visible = true);
  if (ep.reset) ep.reset(); const c = fn(u, t); for (const k in A) if (k !== 'GIR') anim(A[k], T0); if (s.tick) s.tick(T0); world.background = s.sky; world.fog = s.fog || null; return c;
}
