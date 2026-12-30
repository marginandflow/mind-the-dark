// Episode "wave_back": sets, cast and one function per shot. u = 0..1 inside the shot, t = seconds inside it, T0 = global time.
import { T, mat, glow, mesh, box, cyl, grp, PI, blocky, set, tree, house, lampPost, toaster, label } from './kit.js';
let scene, hemi, dir, spot, ptA, ptB, kid, dad, man, gary, extra, G = {};
const { sin, cos, min, max, abs } = Math, ease = x => { x = min(1, max(0, x)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k, mixV = (a, b, k) => a.map((v, i) => mix(v, b[i], k));
const pop = (t, d = .22) => { const k = min(1, max(0, t / d)); return 1 + 2.7 * (k - 1) ** 3 + 1.7 * (k - 1) ** 2; };

function street() {
  const g = grp(scene), lane = 0xe9d9a0; box(90, .2, 90, 0x5c9e4e, 0, -.12, 0, g, 0); box(90, .06, 5, 0x3b3f48, 0, 0, 2, g, 0);
  for (const z of [-2, 5.4]) box(90, .12, 3 - (z > 0 ? 1.2 : 0), 0xaaa79d, 0, .03, z, g, 0); for (let x = -44; x < 45; x += 3.2) box(1.5, .02, .16, lane, x, .045, 2, g, 0);
  G.lamp = lampPost(g, 0, -3.1);
  house(g, -9.5, -11, 0xc9745a, 0x5d3a34, { lit: true }); house(g, 10, -11.5, 0x7a9cc4, 0x34445f, { lit: false }); house(g, 0, -15, 0xd9c48f, 0x6d5136, { lit: true });
  for (const [x, z, s] of [[-4.4, -7, 1.1], [5, -7.4, 1.3], [-15, -6, 1.2], [15.4, -6, 1], [-7, 8, 1], [22, -9, 1.5], [-22, -10, 1.5]]) tree(g, x, z, s);
  for (let x = -26; x < 27; x += 1) if (abs(x) > 3) box(.2, .9, .1, 0xf0ece0, x, .5, -5, g, .02); for (const s of [-1, 1]) box(23, .12, .08, 0xf0ece0, s * 15, .6, -5.05, g, 0);
  return g;
}
function garyHouse() { // day set at x = 60: house with the door open, empty driveway to the right
  const g = grp(scene, 60, 0, 0); box(60, .2, 50, 0x68b356, 0, -.12, 0, g, 0); G.gh = house(g, -1.5, -3, 0xf0a6b4, 0x7b4a5a, { open: true, door: 0x3a8f8a }); tree(g, -7, -1, 1.2); tree(g, 9, -6, 1.4); tree(g, -10, -8, 1.5);
  box(4, .06, 14, 0xa5a39c, 4.2, 0, 3, g, 0); box(2.2, .02, 4.2, 0xd6d3c9, 4.2, .04, 1.6, g, 0);
  for (const s of [-1, 1]) box(.24, .02, 6, 0x2b2b2e, 4.2 + s * .8, .055, 6.4, g, 0); cyl(.35, .35, .01, 0x1d1b20, 4.3, .06, 1.2, g); cyl(.14, .14, .01, 0x1d1b20, 4.75, .06, 1.7, g);
  for (const z of [-.5, 3.7]) box(2.2, .01, .07, 0xffffff, 4.2, .06, z, g, 0); for (const x of [3.1, 5.3]) box(.07, .01, 4.2, 0xffffff, x, .06, 1.6, g, 0);
  box(.16, 1.1, .16, 0x7a5230, -4.6, .55, 3.4, g, .02); box(.5, .4, .7, 0x3565a8, -4.6, 1.25, 3.4, g, .06); label((c, w, h) => { c.fillStyle = '#3565a8'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = '900 92px Rubik'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('GARY', w / 2, h / 2); }, .48, .24, 320, 160, -4.6, 1.25, 3.76, g);
  return g;
}
function counter() { // x = 100: clean toaster-shaped patch between crumbs
  const g = grp(scene, 100, 0, 0); box(8, 3, .2, 0xf3dfb4, 0, 3, -1, g, 0); for (let i = 0; i < 9; i++) for (let j = 0; j < 3; j++) box(.78, .38, .04, (i + j) % 2 ? 0x8ec3bb : 0xe9f3ef, -3.3 + i * .82, 1.95 + j * .42, -.88, g, .02);
  box(8, .16, 1.9, 0xb98a5a, 0, 1.62, 0, g, .03); box(8, 1.6, 1.7, 0xf2efe6, 0, .75, -.05, g, .02);
  box(1.35, .012, .8, 0xe3bd8d, 0, 1.706, 0, g, 0); for (const z of [-.42, .42]) for (let i = 0; i < 6; i++) box(.15, .014, .04, 0xffffff, -.62 + i * .248, 1.71, z, g, 0); for (const x of [-.7, .7]) for (let i = 0; i < 4; i++) box(.04, .014, .13, 0xffffff, x, 1.71, -.32 + i * .21, g, 0);
  let s = 11; const r = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 70; i++) { const a = r() * 6.283, q = .62 + r() * .5; box(.035 + r() * .03, .025, .04, 0x9c6426, cos(a) * q * 1.35, 1.715, sin(a) * q * .8, g, 0); }
  box(.36, .5, .04, 0xffffff, .1, 2.35, -.84, g, .03); for (const q of [-1, 1]) box(.035, .1, .05, 0x333333, .1 + q * .06, 2.37, -.83, g, 0);
  cyl(.2, .17, .42, 0xe0574a, 1.75, 1.9, -.25, g); box(.55, .9, .4, 0xe8b64c, -1.9, 2.12, -.35, g, .05); label((c, w, h) => { c.fillStyle = '#e8b64c'; c.fillRect(0, 0, w, h); c.fillStyle = '#7a2c12'; c.font = '900 74px Rubik'; c.textAlign = 'center'; c.fillText('BREAD', w / 2, 130); }, .5, .5, 300, 240, -1.9, 2.15, -.145, g); return g;
}
function kitchen() { // x = 130
  const g = grp(scene, 130, 0, 0); box(12, .1, 10, 0xa9784f, 0, -.05, 0, g, 0); box(12, 6, .2, 0x55786f, 0, 3, -3.2, g, 0); box(.2, 6, 10, 0x4d6e66, -4, 3, 0, g, 0); box(.2, 6, 10, 0x4d6e66, 4, 3, 0, g, 0);
  box(3.1, .14, 1.9, 0x8a5a34, 0, 1.22, 0, g, .04); for (const x of [-1.3, 1.3]) for (const z of [-.7, .7]) box(.16, 1.2, .16, 0x74492a, x, .6, z, g, .02);
  for (const x of [-.95, .95]) { cyl(.36, .3, .05, 0xf4f1ea, x, 1.32, .1, g); for (let i = 0; i < 6; i++) box(.09, .09, .09, 0x6fb03f, x + cos(i) * .17, 1.39, .1 + sin(i * 1.9) * .15, g, .03); box(.26, .1, .16, 0x9a5230, x, 1.39, .02, g, .04); }
  box(1.5, 1.7, .12, 0xf6f1e4, 0, 3.5, -3.05, g, .02); box(1.25, 1.45, .14, mat(0x141d38), 0, 3.5, -3.04, g, 0); box(.08, 1.45, .17, 0xf6f1e4, 0, 3.5, -3.03, g, 0);
  box(.04, 1.4, .04, 0x222222, 0, 4.9, 0, g, 0); cyl(.12, .5, .35, 0xe0574a, 0, 4.15, 0, g); G.kbulb = cyl(.14, .14, .08, glow(0xffe2a8, 3), 0, 3.97, 0, g); G.kbulb.castShadow = false; for (const s of [-1, 1]) { box(.9, .14, .8, 0x74492a, s * 2.05, .74, 0, g, .03); box(.12, 1.7, .8, 0x74492a, s * 2.5, 1.2, 0, g, .03); } return g;
}
function bedroom() { // second floor: floor y = 3, window wall z = 9 looks at the lamp, door in the wall z = 14
  const g = grp(scene, 0, 3, 9), W = 0x6b7fa8, X = 0xb8a98e; const wall = (w, h, x, y, z) => { box(w, h, .1, W, x, y, z + .05, g, 0); };
  for (const s of [-1, 1]) { wall(2, 4, s * 2.2, 2, 0); box(2.6, 4.6, .12, X, s * 2.5, 2, -.07, g, 0); } wall(2.6, .95, 0, .47, 0); wall(2.6, 1.05, 0, 3.5, 0); box(2.6, .95, .12, X, 0, .47, -.07, g, 0); box(2.6, 1.3, .12, X, 0, 3.6, -.07, g, 0); box(8, 3.4, .12, X, 0, -1.8, -.07, g, 0); for (let i = 0; i < 3; i++) box(8.4 - i * 1.6, .5, 1, 0x5d3a34, 0, 4.5 + i * .5, .2, g, .04);
  for (const s of [-1, 1]) { box(.12, 2.1, .26, 0xf6f1e4, s * 1.24, 1.97, 0, g, .02); box(.5, 2.7, .12, 0xb5483e, s * 1.6, 1.95, .2, g, .05); } for (const y of [.96, 2.99]) box(2.6, .12, .32, 0xf6f1e4, 0, y, 0, g, .02);
  box(6.4, .1, 5.2, 0x8a5f3d, 0, -.05, 2.6, g, 0); for (const s of [-1, 1]) box(.1, 4, 5.2, W, s * 3.2, 2, 2.6, g, 0); G.ceil = box(6.4, .1, 5.2, 0x59698c, 0, 4.02, 2.6, g, 0);
  // back wall with doorway at x = 0 and a lit hall behind
  for (const s of [-1, 1]) box(2.5, 4, .1, W, s * 1.95, 2, 5.05, g, 0); box(1.4, 1.2, .1, W, 0, 3.4, 5.05, g, 0); for (const s of [-1, 1]) box(.12, 2.85, .2, 0xf6f1e4, s * .73, 1.42, 5, g, .02); box(1.6, .12, .2, 0xf6f1e4, 0, 2.85, 5, g, .02);
  box(4, 4, .1, 0xe0b878, 0, 2, 7.6, g, 0); box(4, .1, 2.6, 0x8a5f3d, 0, -.05, 6.3, g, 0);
  box(1.5, .55, 2.6, 0x3e6db5, -2.35, .3, 3.2, g, .08); box(1.3, .25, .6, 0xf4f1ea, -2.35, .65, 4.2, g, .08); box(.9, 1.1, .7, 0x9b6a42, 2.6, .55, 1.2, g, .04); box(.5, .3, .22, 0x22252c, 2.5, 1.26, 1.1, g, .04);
  label((c, w, h) => { c.fillStyle = '#f2c230'; c.fillRect(0, 0, w, h); c.fillStyle = '#1b1512'; c.font = '900 120px Rubik'; c.textAlign = 'center'; c.fillText('KEEP', w / 2, 170); c.fillText('OUT', w / 2, 300); }, .8, .8, 400, 400, -1.95, 2.3, 4.985, g).rotation.y = PI; return g;
}
function photo() { // x = 160: a framed "photo" is a tiny real scene, so the faces always match the cast
  const g = grp(scene, 160, 0, 0); box(12, 10, .2, 0x7d5f6e, 0, 2, -.6, g, 0); for (let x = -5; x < 6; x += .8) box(.1, 10, .02, 0x8b6c7c, x, 2, -.49, g, 0);
  const f = grp(g, 0, 2, 0); for (const s of [-1, 1]) { box(.2, 2.9, .5, 0xc99a3f, s * 1.1, 0, -.2, f, .04); box(2.4, .2, .5, 0xc99a3f, 0, s * 1.4, -.2, f, .04); } box(2.1, 2.7, .04, mat(0xa9dcf5, { emissive: 0xa9dcf5, emissiveIntensity: .25 }), 0, 0, -.44, f, 0); box(2.1, .7, .05, 0x68b356, 0, -1.05, -.41, f, 0);
  const o = { scale: .74 }; G.pMan = blocky({ ...MAN, ...o }); G.pKid = blocky({ ...KID, scale: .34 }); for (const c of [G.pMan, G.pKid]) f.add(c.root); G.frame = f;
  for (const [x, y, c] of [[-2.9, 2.6, 0x9db87a], [2.9, 1.5, 0xd98f6b]]) { box(1.3, 1.6, .16, 0x4b3324, x, y, -.4, g, .03); box(1.05, 1.35, .17, c, x, y, -.39, g, 0); } return g;
}
function signSet() { // x = 190
  const g = grp(scene, 190, 0, 0); box(60, .2, 40, 0x5c9e4e, 0, -.12, 0, g, 0); for (const s of [-1, 1]) box(.16, 3, .16, 0x6b4427, s * .95, 1.3, -.1, g, .02); tree(g, -3.4, -4, 1.2); tree(g, 3.8, -5, 1.4); tree(g, .4, -9, 1.6); house(g, -7, -12, 0xc9745a, 0x5d3a34, { lit: true }); house(g, 6, -13, 0x7a9cc4, 0x34445f, { lit: true });
  box(2.5, 1.9, .12, 0xf4efe0, 0, 2.25, 0, g, .06);
  label((c, w, h) => { c.fillStyle = '#f4efe0'; c.fillRect(0, 0, w, h); c.strokeStyle = '#b3261e'; c.lineWidth = 22; c.strokeRect(22, 22, w - 44, h - 44); c.fillStyle = '#b3261e'; c.textAlign = 'center'; c.font = '900 160px Rubik'; c.fillText('DO NOT', w / 2, 220); c.fillText('WAVE BACK', w / 2, 390, w - 120); c.fillStyle = '#1b1512'; c.font = '700 66px Rubik'; c.fillText('He gets ideas.', w / 2, 520); c.font = '700 50px Rubik'; c.fillText('Town Council', w / 2, 630); }, 2.4, 1.8, 960, 720, 0, 2.25, .07, g); return g;
}
const KID = { skin: 0xf0b98d, shirt: 0xf2b21d, pants: 0x3a5a94, hair: 0x5a321a, messy: true, shoes: 0xe8e6e0 };
const MAN = { skin: 0xf0b98d, shirt: 0x2f7d4f, jacket: 0xe3dcc6, pants: 0x4a3a2c, hair: 0x5a321a, beard: true, beanie: 0xe8641b, cuff: 0xffa24a };
export function build(s) {
  scene = s; hemi = new T.HemisphereLight(0xffffff, 0x445544, 1); dir = new T.DirectionalLight(0xffffff, 1); dir.castShadow = true; dir.shadow.mapSize.set(2048, 2048); Object.assign(dir.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 1, far: 60 }); dir.shadow.bias = -.0006; dir.shadow.normalBias = .03;
  spot = new T.SpotLight(0xffd08a, 0, 16, .62, .55, 1.2); spot.position.set(0, 4.85, -1.9); spot.target.position.set(0, 0, -1.9); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); spot.shadow.bias = -.002; ptA = new T.PointLight(0xffffff, 0, 14, 1.5); ptB = new T.PointLight(0xffffff, 0, 14, 1.5); s.add(hemi, dir, dir.target, spot, spot.target, ptA, ptB);
  G.street = street(); G.gary = garyHouse(); G.counter = counter(); G.kitchen = kitchen(); G.bed = bedroom(); G.photo = photo(); G.sign = signSet();
  kid = blocky({ ...KID, scale: .82 }); man = blocky({ ...MAN, scale: 1.04 }); dad = blocky({ skin: 0xe6c3a5, shirt: 0xf4f4f6, tie: 0xb3261e, pants: 0x23252e, hair: 0x14110f, scale: 1.06 }); gary = blocky({ skin: 0xe9a07c, shirt: 0xf26d85, stripe: 0xffe08a, short: true, pants: 0xcdb88a, hair: 0x8d8d8d, bald: true, stache: true });
  s.add(kid.root, man.root, dad.root, gary.root); G.toaster = toaster(s); G.toaster.position.y = -50;
}
// lighting per place: [sky, hemi colour, hemi, dir colour, dir, dir offset, environment]
const LOOK = { night: [0x111a38, 0x7f97e0, .95, 0x8fa8ff, .75, [-9, 14, 9], .12], day: [0x9ad6f7, 0xffffff, 1.5, 0xfff0d2, 2.7, [7, 12, 9], .3], dusk: [0x2a2450, 0xb7a5f0, 1.0, 0xffb27a, 1.3, [8, 7, 10], .18], kitchen: [0x0d0f18, 0xffe2b8, .55, 0xffdca8, .5, [2, 9, 6], .12], photo: [0x0d0f18, 0xc7d0ff, .75, 0xffe6c2, 1.7, [4, 5, 9], .15] };
function place(sets, look, at, o = {}) {
  for (const k of ['street', 'gary', 'counter', 'kitchen', 'bed', 'photo', 'sign']) G[k].visible = sets.includes(k); for (const c of [kid, man, dad, gary]) c.root.visible = false; G.toaster.visible = false;
  const [sky, hc, hi, dc, di, off, env] = LOOK[look]; scene.background = new T.Color(sky); hemi.color.set(hc); hemi.intensity = hi; dir.color.set(dc); dir.intensity = di; dir.target.position.set(...at); dir.position.set(at[0] + off[0], at[1] + off[1], at[2] + off[2]); scene.environmentIntensity = env;
  spot.intensity = o.lamp ? 170 : 0; G.lamp.cone.visible = !!o.lamp;
  for (const [l, v] of [[ptA, o.a], [ptB, o.b]]) { l.intensity = v ? v[4] : 0; if (v) { l.color.set(v[3]); l.position.set(v[0], v[1], v[2]); } }
}
const cam = (p, l, f, roll = 0) => ({ p, l, f, roll });
const wave = (t, s = 9) => [0, 2.72 + .3 * sin(t * s)], shoo = (t, k = 0) => [-1.25 - .55 * sin(t * 11 + k), .45 + .35 * sin(t * 11 + k)];
const MZ = -1.85, night = (o = {}) => place(['street'], 'night', [0, 0, 1], { lamp: true, ...o }), manWave = (T0, o = {}) => set(man, 0, .1, MZ, 0, { aL: wave(T0), ...o });
const room = (o = {}) => place(['street', 'bed'], 'night', [0, 3, 8], { lamp: true, a: [0, 6.2, 11.2, 0x9db4ff, 7], b: [0, 5.6, 15.4, 0xffb765, 16], ...o });
const kitch = (o = {}) => place(['kitchen'], 'kitchen', [130, 0, 0], { a: [130, 3.7, 0.2, 0xffd9a0, 13], b: [130, 3.2, 4.5, 0xffe6cc, 7], ...o });
const seat = { lL: -1.45, lR: -1.45 }, blink = (T0, e = 'open') => T0 % 2.3 < .11 ? 'closed' : e;
const inDoor = (o) => set(dad, 0, 3, 14.15, PI, { eyes: 'creepy', mouth: 'grin', ...o });

const SHOTS = {
  hook(u, t, T0) { night(); manWave(T0, { eyes: 'wide', mouth: 'flat' }); return cam(mixV([.5, 1.9, 5.2], [.15, 2.1, 1.9], ease(u)), [0, 1.75, MZ], 40); },
  lamp(u, t, T0) { night(); set(man, 0, .1, MZ, 0, { eyes: 'open' }); return cam(mixV([-5, 4.4, 11.5], [-2.6, 3.4, 9], ease(u)), [0, 1.9, -2], 42); },
  waves(u, t, T0) { night(); manWave(T0); return cam([.3, 1.7, mix(2.6, 2.1, u)], [0, 1.55, MZ], 44); },
  sign(u) { place(['sign'], 'night', [190, 1, 0], { a: [190.6, 3.4, 3, 0xffe2b0, 16] }); return cam([190 + mix(.7, .2, u), 2.1, mix(7.6, 6.7, ease(u))], [190, 1.75, 0], 40, .03); },
  gary(u, t, T0) { night({ a: [2.6, 3.2, 8, 0xffd9b0, 9] }); manWave(T0, { eyes: 'wide', mouth: 'o' }); set(gary, .95, .1, 5.4, PI + .1, { aR: wave(T0, 12), eyes: 'open', mouth: 'smile', head: [0, -.3 - .55 * ease(u * 1.6), 0] }); return cam([mix(3.3, 3, u), 2.2, 9], [.85, 1.5, 3.4], 44); },
  gone(u, t) { place(['gary'], 'day', [60, 0, 0]); G.gh.door.rotation.y = -1.5 + .16 * sin(t * 3); return cam([mix(61.2, 60.2, u), 2.3, mix(9.5, 6.6, ease(u))], [59.5, 1.75, -1], 44); },
  car(u) { place(['gary'], 'day', [62, 0, 0]); set(kid, 62.5, .04, 1.2, 1.0, { eyes: 'open', mouth: 'flat', head: [.35, 0, 0] }); return cam([mix(66.4, 66, u), 4.6, 10], [63.7, .35, 1.6], 42); },
  toaster(u) { place(['counter'], 'day', [100, 1, 0]); return cam([100, mix(3.5, 3.1, u), mix(3.3, 2.5, ease(u))], [100, 1.72, -.05], 42); },
  took(u, t, T0) { kitch(); set(dad, 131.55, .02, 0, -PI / 2 - .25 + .0, { ...seat, eyes: 'open', mouth: t % .3 < .16 ? 'talk' : 'smile', aL: [-1.0, .05], aR: [-1.0, .05] }); set(kid, 128.4, .12, 0, PI / 2, { ...seat, aL: [-.9, .1], aR: [-.9, .1] }); return cam([mix(129.9, 130, u), 2.9, mix(9.4, 8.9, u)], [130, 1.35, 0], 46); },
  why(u, t, T0) { kitch(); set(kid, 128.45, .12, 0, .95, { ...seat, eyes: blink(T0, 'wide'), look: 1, mouth: t % .26 < .14 ? 'talk' : 'flat', head: [0, .15, .08 * sin(t * 4)], aL: [-1.5, .5], aR: [-1.5, .5] }); return cam([mix(130.35, 130.2, u), 1.95, 2.6], [128.75, 1.3, .1], 44); },
  bed(u, t) { kitch({ a: [130.8, 3.7, .2, 0xffc98a, 9 - 5 * ease(u)], b: [130.4, 1.2, 2.6, 0xffe6cc, 5] }); set(dad, 131.5, .02, 0, -.95, { ...seat, eyes: u > .72 ? 'creepy' : 'open', mouth: u > .72 ? 'grin' : 'flat', aL: [-.9, .05], aR: [-.9, .05] }); return cam([mix(129.8, 130.35, ease(u)), 2.15, mix(2.4, 1.75, ease(u))], [131.3, 1.75, .1], 42); },
  look(u, t, T0) { room(); set(kid, -.5, 3, 10.2, PI); manWave(T0); return cam([mix(.9, .6, ease(u)), 5.5, mix(13.6, 12.2, ease(u))], [mix(.1, .05, u), mix(4, 3.3, u), 6], mix(44, 34, ease(u))); },
  crying(u, t, T0) { night(); set(man, 0, .1, MZ, 0, { aL: wave(T0), eyes: 'sad', mouth: 'frown', cry: T0 }); return cam([0, 1.95, mix(1.7, .75, ease(u))], [0, 1.78, MZ], 40); },
  hello(u, t, T0) { night(); set(man, 0, .1, MZ, 0, { aL: wave(T0), eyes: 'sad', mouth: 'frown', cry: T0 }); return cam([mix(-1.9, -1.4, u), 1.4, 2.5], [0, 1.6, MZ], 44); },
  getout(u, t, T0) { night(); set(man, 0, .1, MZ, 0, { aL: shoo(t), aR: shoo(t), eyes: 'wide', mouth: t % .4 < .26 ? 'o' : 'frown', cry: T0, lean: [.12, 0, 0] }); return cam([.2 + .03 * sin(t * 40), 1.75, mix(2.5, 1.5, pop(t))], [0, 1.55, MZ], 46, .02 * sin(t * 31)); },
  turn(u, t) { room(); inDoor({ eyes: 'open', mouth: 'flat' }); dad.root.visible = false; const k = ease(u * 1.5); manWave(t); set(kid, 0, 3, 10.5, PI - PI * k, { eyes: 'wide', mouth: k > .7 ? 'talk' : 'o' }); return cam([.4, 4.75, 13.6], [0, 4.3, 10], 42); },
  door(u, t) { room(); inDoor(); set(kid, -.75, 3, 11.4, .18, {}); return cam([mix(.35, .2, u), 4.7, mix(9.6, 10.3, pop(t, .35))], [.05, 4.5, 14.1], 42); },
  ask(u, t) { room({ a: [.2, 4.3, 11.9, 0xbfd0ff, 5] }); inDoor({ head: [0, 0, .32 * ease(u * 1.4)], eyes: 'creepy', mouth: t % .34 < .2 ? 'grin' : 'talk' }); return cam([0, 4.95, mix(11, 11.7, u)], [0, 4.7, 14.1], 42); },
  no(u, t, T0) { room({ a: [.6, 4.6, 12.7, 0xffcf9a, 6] }); set(kid, 0, 3, 10.6, 0, { eyes: 'wide', look: Math.round(sin(t * 9)), mouth: t < .7 ? 'flat' : 'o', aL: [.1 * sin(t * 40), .02], aR: [.1 * cos(t * 37), .02], head: [0, .22 * sin(t * 9), 0] }); set(man, 0, .1, MZ, 0, { aL: shoo(t), aR: shoo(t), eyes: 'wide', mouth: 'o' }); return cam([0, 4.5, 12.9], [0, 4.3, 10.6], 44); },
  good(u, t) { room({ a: [.1, 4.2, 12.6, 0xbfd0ff, 4] }); inDoor({ aR: [-1.1 * ease(u * 2), .1] }); return cam([0, 5.05, mix(12.0, 12.4, u)], [0, 4.92, 14.1], 44); },
  photo(u, t) { place(['photo'], 'photo', [160, 2, 0], { b: [160, 2.4, 3, 0xffe2b0, 5] }); mini(t); return cam([mix(162.4, 161.2, ease(u)), 2.5, mix(7.4, 6.2, ease(u))], [160, 1.7, 0], 42, -.03); },
  holding(u, t) { place(['photo'], 'photo', [160, 2, 0], { b: [160, 2.4, 3, 0xffe2b0, 5] }); mini(t); return cam([160.1, 2.3, mix(4.6, 2.7, ease(u * 1.2))], [160, mix(1.75, 1.85, u), 0], 42); },
  real(u, t, T0) { night(); set(man, 0, .1, MZ, 0, { eyes: 'sad', mouth: u > .55 ? 'smile' : 'frown', cry: T0, aL: u > .5 ? wave(T0, 7) : [0, .06] }); return cam([0, 1.95, mix(3.4, 1.5, ease(u))], [0, 1.7, MZ], 40); },
  plan(u, t, T0) { room({ lamp: true, a: [0, 4.9, 7.4, 0xffd9a0, 6], b: [0, 5.6, 12.6, 0xffb765, 5] }); set(kid, .35, 3, 9.95, PI, { aR: u > .45 ? wave(T0, 11) : [0, .06], eyes: 'open', mouth: u > .45 ? 'smile' : 'flat' }); inDoor({}); dad.root.position.set(-.65, 3, 12.6); return cam([mix(-.9, -.4, u), 4.7, mix(3.4, 5.2, ease(u))], [0, 4.45, 9], 42); },
  end(u, t, T0) { place(['street', 'bed'], 'night', [0, 0, 1], { lamp: true, a: [1, 3, 2.5, 0xffe0b0, 9] }); set(man, -.85, .1, MZ + .1, .12, { eyes: blink(T0), mouth: 'smile', aL: [0, .35] }); set(dad, 1.5, .1, -5.6, -.12, { eyes: 'creepy', mouth: 'grin' }); set(kid, .28, .1, MZ + .2, -.05, { eyes: blink(T0 + .4), mouth: 'smile', aL: [-1.2, -.2], aR: [-1.2, -.2] }); G.toaster.visible = true; G.toaster.position.set(.24, .92, MZ + .92); const j = max(0, t - .95); G.toaster.toast.forEach((s, i) => { s.position.y = .3 + max(0, 1.7 * j - 5.2 * j * j) + min(.12, j); }); return cam([-.12, 1.75, mix(4.4, 3.7, ease(u))], [-.12, 1.35, MZ], 42); },
};
function mini(t) { set(G.pMan, .02, -1.3, -.1, 0, { eyes: 'open', mouth: 'smile', aL: [-1.0, -.35], aR: [-1.0, -.35] }); set(G.pKid, .02, -1.02, .24, 0, { eyes: 'open', mouth: 'smile' }); }
export function show(name, u, t, T0) { return SHOTS[name](u, t, T0); }
