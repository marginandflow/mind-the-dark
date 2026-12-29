// Locations. Each returns { g: Group, lights } and is built once.
import { T, mat, glow, mesh, box, cyl, ball, cone, cap, tube, grp, canvasTex, texMat, sign, cart } from './lib.js';
const PI = Math.PI; let sd = 11; export const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
export const snow = mat(0xeef4ff, { roughness: 1 });
export function sun(g, color, i, x, y, z, r = 9, tx = 0, ty = 1, tz = 0) {
  const l = new T.DirectionalLight(color, i); l.position.set(x, y, z); l.target.position.set(tx, ty, tz); l.castShadow = true; const c = l.shadow.camera;
  c.left = c.bottom = -r; c.right = c.top = r; c.near = .1; c.far = 60; l.shadow.mapSize.set(2048, 2048); l.shadow.bias = -.0004; l.shadow.normalBias = .03; l.shadow.radius = 4; g.add(l, l.target); return l;
}
export const pt = (g, c, i, x, y, z, d = 12) => { const l = new T.PointLight(c, i, d, 1.6); l.position.set(x, y, z); g.add(l); return l; };
export function skyTex(top, mid, low, stars) {
  return canvasTex(512, 1024, (g, w, h) => {
    const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, top); q.addColorStop(.55, mid); q.addColorStop(1, low); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = '#fff';
    for (let i = 0; i < stars; i++) { g.globalAlpha = .3 + rnd() * .7; g.beginPath(); g.arc(rnd() * w, rnd() * h * .7, .6 + rnd() * 1.1, 0, 7); g.fill(); }
  });
}
export function inst(geo, m, list, g, sh = true) { // list of [x,y,z,ry,color?]
  const o = new T.InstancedMesh(geo, m, list.length), d = new T.Object3D(), c = new T.Color();
  list.forEach((a, i) => { d.position.set(a[0], a[1], a[2]); d.rotation.set(0, a[3] || 0, 0); d.updateMatrix(); o.setMatrixAt(i, d.matrix); if (a[4] !== undefined) o.setColorAt(i, c.set(a[4])); });
  o.castShadow = o.receiveShadow = sh; o.frustumCulled = false; g.add(o); return o;
}
export function skyline(g, z, n, y0 = 0, w = 90) {
  const t = canvasTex(128, 256, (c, W, H) => { c.fillStyle = '#1a2448'; c.fillRect(0, 0, W, H); for (let i = 0; i < 12; i++) for (let j = 0; j < 26; j++) if (rnd() < .45) { c.fillStyle = rnd() < .8 ? '#ffd98a' : '#9fd0ff'; c.fillRect(6 + i * 10, 6 + j * 9.6, 5, 5); } });
  const m = new T.MeshBasicMaterial({ map: t });
  for (let i = 0; i < n; i++) { const h = 14 + rnd() * 20; mesh(new T.BoxGeometry(5 + rnd() * 3, h, 4), m, (i / (n - 1) - .5) * w, y0 + h / 2, z - rnd() * 14, g).castShadow = false; }
}
export function flakes(g, n, bx, by, bz, cx = 0, cz = 0) {
  const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { p[i * 3] = cx + (rnd() - .5) * bx; p[i * 3 + 1] = rnd() * by; p[i * 3 + 2] = cz + (rnd() - .5) * bz; }
  const b = new T.BufferGeometry(); b.setAttribute('position', new T.BufferAttribute(p.slice(), 3)); const f = new T.Points(b, new T.PointsMaterial({ color: 0xffffff, size: .075, map: canvasTex(32, 32, g => { g.fillStyle = '#fff'; g.arc(16, 16, 13, 0, 7); g.fill(); }), transparent: true, depthWrite: false })); g.add(f);
  return t => { const a = b.attributes.position; for (let i = 0; i < n; i++) { a.setY(i, ((p[i * 3 + 1] - t * (.7 + (i % 5) * .12)) % by + by) % by); a.setX(i, p[i * 3] + Math.sin(t + i) * .15); } a.needsUpdate = true; };
}
export const BULBS = [0xff3b30, 0x34d158, 0xffcc00, 0x3a9bff, 0xff5fc4];
export function lights(g, a, b, sag, n) { // sagging string of coloured bulbs
  const P = k => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k - Math.sin(k * PI) * sag, a[2] + (b[2] - a[2]) * k];
  tube([0, .25, .5, .75, 1].map(P), .012, 0x1c2a1c, g); for (let i = 0; i <= n; i++) { const [x, y, z] = P(i / n); ball(.055, glow(BULBS[i % 5], 2.2), x, y - .05, z, g).castShadow = false; }
}
export function tree(g, x, z, s = 1, decor = true) {
  const t = grp(g, x, 0, z), gr = mat(0x1f6b3a, { roughness: 1 }); t.scale.setScalar(s); cyl(.1, .13, .4, 0x5a3720, 0, .2, 0, t);
  for (const [r, h, y] of [[.95, .95, .75], [.76, .85, 1.25], [.55, .75, 1.72], [.34, .6, 2.12]]) cone(r, h, gr, 0, y, 0, t, 28);
  if (decor) { for (let i = 0; i < 46; i++) { const k = i / 46, y = .45 + k * 1.75, r = .93 * (1 - k * .82), a = i * 2.4; ball(i % 3 ? .035 : .07, i % 3 ? glow(BULBS[i % 5], 2) : mat(BULBS[(i / 3 | 0) % 5], { roughness: .2, metalness: .3 }), Math.cos(a) * r, y, Math.sin(a) * r, t); } const st = mesh(new T.OctahedronGeometry(.16), glow(0xffd84a, 1.6), 0, 2.52, 0, t); st.scale.z = .5; }
  else for (const [r, y] of [[.7, .98], [.55, 1.46], [.38, 1.92]]) cone(r, .42, snow, 0, y + .17, 0, t);
  return t;
}
export function trash(g, x, z) { const t = grp(g, x, 0, z), m = mat(0x7d858c, { metalness: .5, roughness: .45 }); cyl(.36, .31, .9, m, 0, .45, 0, t); for (const y of [.25, .5, .75]) mesh(new T.TorusGeometry(.345, .018, 8, 32), m, 0, y, 0, t).rotation.x = PI / 2; mesh(new T.TorusGeometry(.36, .03, 8, 32), m, 0, .9, 0, t).rotation.x = PI / 2; return t; }
export function snowman(g, x, z) { const s = grp(g, x, 0, z); ball(.52, snow, 0, .45, 0, s); ball(.38, snow, 0, 1.1, 0, s); ball(.27, snow, 0, 1.62, 0, s); for (const q of [-1, 1]) ball(.03, 0x111111, q * .09, 1.68, .245, s); const n = cone(.04, .26, 0xff8a1f, 0, 1.6, .36, s); n.rotation.x = PI / 2; for (const y of [1, 1.18]) ball(.035, 0x111111, 0, y, .375, s); cyl(.27, .27, .03, 0x15151a, 0, 1.83, 0, s); cyl(.18, .18, .26, 0x15151a, 0, 1.97, 0, s); mesh(new T.TorusGeometry(.24, .06, 10, 30), 0x2f7de1, 0, 1.4, 0, s).rotation.x = PI / 2; return s; }

export function street() {
  const g = new T.Group(), L = [];
  mesh(new T.BoxGeometry(8, .1, 130), mat(0x34343f, { roughness: .6 }), 0, -.05, -42, g); const tile = canvasTex(256, 256, (c, w) => { c.fillStyle = '#c9d3e6'; c.fillRect(0, 0, w, w); c.strokeStyle = '#a7b3cb'; c.lineWidth = 6; c.strokeRect(0, 0, w, w); c.fillStyle = '#f3f7ff'; for (let i = 0; i < 9; i++) { c.beginPath(); c.ellipse(rnd() * w, rnd() * w, 20 + rnd() * 40, 10 + rnd() * 18, 0, 0, 7); c.fill(); } }, [3, 110]);
  for (const s of [-1, 1]) { mesh(new T.BoxGeometry(3.4, .18, 130), texMat(tile), s * 5.7, .09, -42, g); mesh(new T.BoxGeometry(.5, .3, 130), snow, s * 4.05, .1, -42, g); }
  for (let z = 18; z > -90; z -= 3) box(.16, .012, 1.4, 0xe9e9f2, 0, .006, z, g, 0);
  const cols = [0xd9836b, 0x7ea6c9, 0xe0b66f, 0x9a86c4, 0x86b59a, 0xc97f95, 0xd8cdb8], W = [], F = [], SL = [], shops = ['BAKERY', 'TOYS', 'PUB', 'BOOKS', 'PIZZA', 'SOCKS', 'CHEESE']; let k = 0;
  for (const s of [-1, 1]) for (let z = 14; z > -78; z -= 8) {
    const h = 9 + (k * 5 % 4) * 1.4, c = cols[(k * 3 + (s > 0 ? 2 : 0)) % 7], x = s * 9.4; box(4, h, 7.9, mat(c), x, h / 2, z, g, .03); box(4.5, .35, 8, 0xf2ecdf, x, h, z, g, .04); box(4.4, .22, 7.9, snow, x, h + .26, z, g, .08); box(4.2, .16, 7.94, 0xf2ecdf, x, 3.35, z, g, .02);
    for (let y = 4.6; y < h - .8; y += 2) for (const dz of [-2.6, -.9, .9, 2.6]) { const lit = rnd() < .62; W.push([s * 7.37, y, z + dz, 0, lit ? 0xffcf6b : 0x2b3a63]); F.push([s * 7.36, y, z + dz]); SL.push([s * 7.25, y - .72, z + dz]); }
    const sc = [0x8f1f3a, 0x1f5c46, 0x24407f, 0x7a3f16][k % 4]; box(.3, 2.9, 7.5, sc, s * 7.36, 1.6, z, g, .03); box(.1, 1.75, 4.6, glow(0xffdf9a, .75), s * 7.2, 1.6, z + .9, g, .01); box(.14, 2.2, 1.2, 0x3a2416, s * 7.18, 1.25, z - 2.7, g, .03); ball(.05, 0xe8c04a, s * 7.08, 1.2, z - 2.3, g);
    for (let i = 0; i < 9; i++) box(.16, .25 + rnd() * .5, .3, BULBS[(rnd() * 5) | 0], s * 7.16, 1.05 + rnd() * .1, z - 1.1 + i * .5, g, .03); for (const q of [-.7, .9, 2.4]) box(.12, 1.8, .07, sc, s * 7.13, 1.6, z + q, g, .01);
    const sg = sign(shops[k % 7], 4.2, .62, '#' + sc.toString(16).padStart(6, '0'), '#fff3d6', s * 7.19, 2.9, z + .6, g, .7); sg.rotation.y = -s * PI / 2; const aw = box(1.1, .08, 5, sc, s * 6.75, 2.52, z + .9, g, .03); aw.rotation.z = -s * -.3; const as = box(1.05, .09, 4.9, snow, s * 6.77, 2.59, z + .9, g, .04); as.rotation.z = s * .3; k++;
  }
  inst(new T.BoxGeometry(.12, 1.15, .78), new T.MeshStandardMaterial({ color: 0xffffff, emissive: 0x6b4a18, emissiveIntensity: .55, roughness: .4 }), W, g, false); inst(new T.BoxGeometry(.08, 1.35, .98), mat(0xfaf5ea), F, g, false); inst(new T.BoxGeometry(.34, .14, 1.1), snow, SL, g); inst(new T.BoxGeometry(.14, .06, .8), mat(0xfaf5ea), W.map(a => [a[0] - Math.sign(a[0]) * .02, a[1], a[2]]), g, false); inst(new T.BoxGeometry(.14, 1.2, .06), mat(0xfaf5ea), W.map(a => [a[0] - Math.sign(a[0]) * .02, a[1], a[2]]), g, false);
  for (let z = 10; z > -70; z -= 12) { for (const s of [-1, 1]) { const x = s * 4.6, zz = z + s * 3; cyl(.06, .1, 4.2, 0x1b1d28, x, 2.2, zz, g); ball(.2, glow(0xffe3a3, 2.4), x, 4.45, zz, g); cone(.3, .22, snow, x, 4.7, zz, g); } lights(g, [-7.2, 6.4, z], [7.2, 6.4, z], 1.2, 22); }
  for (const [x, z] of [[-4.6, 7], [4.6, 1], [-4.6, -5]]) pt(g, 0xffc873, 16, x * .9, 4.2, z, 13);
  [[0x7b2fd0, -3, -9], [0x2aa04a, 3, -14], [0xf0a21c, -3, -20], [0xe04038, 3, -27], [0x3a7be0, -3, -34], [0xffffff, 3, -41]].forEach(([c, x, z]) => { const v = cart(c, g); v.position.set(x, 0, z); box(1.4, .1, 1.8, snow, 0, 1.55, -.2, v, .05); });
  g.bin = trash(g, 5.6, 2.6); g.bin.position.y = .18; g.man = snowman(g, -5.3, 1.2); g.man.position.y = .18; tree(g, -5.9, -10, 1.3).position.y = .18; skyline(g, -96, 16);
  sun(g, 0x9fb8ff, 1.5, -7, 13, 9, 12, 0, 1, 0); g.add(new T.HemisphereLight(0x93a6ea, 0x57506a, 1.1)); g.sky = skyTex('#0b1238', '#233268', '#4a5596', 230); g.fog = new T.Fog(0x3a4680, 30, 120); g.tick = flakes(g, 700, 18, 9, 34, 0, -4); return g;
}
export function roof() {
  const g = new T.Group(), t = canvasTex(512, 512, (c, w) => { c.fillStyle = '#7a3d35'; c.fillRect(0, 0, w, w); for (let j = 0; j < 8; j++) for (let i = -1; i < 8; i++) { c.fillStyle = ['#8f4a3e', '#84443a', '#995347'][(i + j * 3 + 9) % 3]; c.fillRect((i + (j % 2) * .5) * 64 + 2, j * 64, 60, 58); } }, [6, 3]);
  for (const s of [-1, 1]) { const r = mesh(new T.BoxGeometry(18, .25, 7), texMat(t), 0, -2.0, s * 2.85, g); r.rotation.x = s * .62; const q = box(18, .2, 3.4, snow, 0, -.93, s * 1.42, g, .1); q.rotation.x = s * .62; } cap(.2, 18, snow, 0, .02, 0, g).rotation.z = PI / 2;
  const br = canvasTex(256, 256, (c, w) => { c.fillStyle = '#d9c9b8'; c.fillRect(0, 0, w, w); for (let j = 0; j < 8; j++) for (let i = -1; i < 4; i++) { c.fillStyle = ['#a9493a', '#b85443', '#983f33'][(i + j + 6) % 3]; c.fillRect((i + (j % 2) * .5) * 64 + 3, j * 32 + 3, 58, 26); } }, [2, 2]);
  const ch = g.ch = grp(g, 1.1, 0, .4); mesh(new T.BoxGeometry(1.3, 2.2, 1.3), texMat(br), 0, .2, 0, ch); for (const [x, z, w, d] of [[0, .6, 1.6, .3], [0, -.6, 1.6, .3], [.65, 0, .3, 1.5], [-.65, 0, .3, 1.5]]) { box(w, .22, d, 0xe6dccb, x, 1.35, z, ch, .04); box(w, .1, d, snow, x, 1.5, z, ch, .05); } mesh(new T.BoxGeometry(1.05, .05, 1.05), 0x0c0a0a, 0, 1.31, 0, ch);
  const mo = mesh(new T.CircleGeometry(5.2, 64), new T.MeshBasicMaterial({ color: 0xfff3c9, fog: false }), -2.5, 9, -40, g); mo.castShadow = false; for (const [x, y, r] of [[1.6, 1.2, .8], [-1.5, -.6, 1.1], [.6, -2.2, .6]]) mesh(new T.CircleGeometry(r, 32), new T.MeshBasicMaterial({ color: 0xf0dfa6 }), -2.5 + x, 9 + y, -39.9, g);
  skyline(g, -46, 14, -22, 70); lights(g, [-9, .5, .25], [9, .5, .25], .25, 40); sun(g, 0xb9c8ff, 2.4, -5, 8, 7, 7, .5, 1, 0); pt(g, 0xffb45e, 10, 3, 2.5, 4, 12); g.add(new T.HemisphereLight(0x93a6ea, 0x57506a, 1.2)); g.sky = skyTex('#0a1034', '#22316b', '#5561a5', 260); g.tick = flakes(g, 500, 14, 9, 14, 0, 0); return g;
}
export function floorTex(a, b, n) { return canvasTex(512, 512, (c, w) => { for (let i = 0; i < 8; i++) { c.fillStyle = [a, b][i % 2]; c.fillRect(0, i * 64, w, 64); c.fillStyle = 'rgba(0,0,0,.25)'; c.fillRect(0, i * 64, w, 3); c.fillRect((i * 197) % w, i * 64, 4, 64); } }, n); }
export const wall = (a, b) => canvasTex(256, 256, (c, w) => { c.fillStyle = a; c.fillRect(0, 0, w, w); c.fillStyle = b; for (let i = 0; i < 4; i++) c.fillRect(i * 64, 0, 30, w); }, [5, 1]);
export function room(g, wt, ft, H = 7.5) {
  mesh(new T.BoxGeometry(12, .1, 12), texMat(ft), 0, -.05, 0, g); const M = texMat(wt); mesh(new T.BoxGeometry(12, H, .1), M, 0, H / 2, -4, g); for (const s of [-1, 1]) mesh(new T.BoxGeometry(.1, H, 12), M, s * 4.6, H / 2, 0, g).castShadow = false; box(12, .2, .06, 0xfaf5ea, 0, .1, -3.93, g, .01); for (const s of [-1, 1]) box(.06, .2, 12, 0xfaf5ea, s * 4.53, .1, 0, g, .01);
}
export function win(g, x, y, z, w, h, c = 0x1d2b5c, e = .6) { const q = grp(g, x, y, z); box(w, h, .06, glow(c, e), 0, 0, 0, q, 0); for (const s of [-1, 1]) { box(.1, h + .2, .16, 0xfaf5ea, s * w / 2, 0, .03, q); box(w + .2, .1, .16, 0xfaf5ea, 0, s * h / 2, .03, q); const cu = cyl(.2, .26, h + .7, 0xc2312f, s * (w / 2 + .16), -.1, .14, q, 10); cu.scale.z = .5; } box(.05, h, .1, 0xfaf5ea, 0, 0, .03, q); box(w, .05, .1, 0xfaf5ea, 0, 0, .03, q); cyl(.03, .03, w + 1, 0x8a5a2b, 0, h / 2 + .3, .16, q).rotation.z = PI / 2; return q; }
export const pic = (g, x, y, z, w, h, a, b) => { box(w + .12, h + .12, .06, 0x5a3720, x, y, z, g); mesh(new T.PlaneGeometry(w, h), texMat(canvasTex(256, 256, c => { c.fillStyle = a; c.fillRect(0, 0, 256, 256); c.fillStyle = b; c.beginPath(); c.arc(170, 90, 40, 0, 7); c.fill(); c.beginPath(); c.moveTo(0, 256); c.lineTo(90, 110); c.lineTo(180, 256); c.fill(); })), x, y, z + .035, g); };
export function living() {
  const g = new T.Group(); room(g, wall('#38706b', '#2f625e'), floorTex('#9a6238', '#8d5831', [2, 2]));
  const f = grp(g, -1.9, 0, -3.55), br = mat(0xb35a47); for (const s of [-1, 1]) box(.42, 1.5, .8, br, s * .85, .75, 0, f, .02); box(2.12, .4, .8, br, 0, 1.45, 0, f, .02); box(1.4, 3.6, .55, br, 0, 3.3, -.1, f, .02); box(2.5, .16, 1, 0x6b4224, 0, 1.72, .04, f, .03); mesh(new T.BoxGeometry(1.3, 1.3, .1), 0x140d0b, 0, .65, -.3, f);
  g.fire = [0, 1, 2, 3, 4].map(i => cone(.13, .5 + (i % 2) * .2, glow([0xff5a0a, 0xffa510][i % 2], .9), -.36 + i * .18, .4, -.1 + (i % 2) * .1, f)); for (const q of [-.3, .3]) { const l = cyl(.08, .08, 1, 0x5a3720, 0, .12, q * .4, f); l.rotation.z = PI / 2; } [-.8, 0, .8].forEach((x, i) => { cap(.085, .26, [0xc9151b, 0x2a8a4a, 0xc9151b][i], x, 1.36, .5, f); cap(.075, .1, [0xc9151b, 0x2a8a4a, 0xc9151b][i], x + .07, 1.2, .52, f).rotation.z = PI / 2; box(.22, .1, .2, 0xffffff, x, 1.58, .5, f, .04); }); for (const x of [-1, -.6, .7, 1]) { cyl(.04, .04, .22, 0xfff7e2, x, 1.9, .1, f); ball(.03, glow(0xffc45a, 3), x, 2.05, .1, f, [.8, 1.5, .8]); }
  g.fl = pt(g, 0xff8a3a, 14, -1.9, .9, -2.6, 9); g.tree = tree(g, 1.9, -2.7, 1.25); [[1.1, -1.8, .4, 0xc9151b], [2.4, -1.6, .5, 0x3a7be0], [2.9, -2.1, .35, 0xffcc00], [1.6, -1.5, .3, 0x2a8a4a]].forEach(([x, z, s, c]) => { box(s, s, s, c, x, s / 2, z, g, .02); box(s * 1.02, s * 1.02, s * .2, 0xfff4da, x, s / 2, z, g, .01); box(s * .2, s * 1.02, s * 1.02, 0xfff4da, x, s / 2, z, g, .01); });
  const so = g.sofa = grp(g, 3.4, 0, .6), sm = mat(0xd8913a, { roughness: 1 }); so.rotation.y = -PI / 2; box(2.4, .45, .95, sm, 0, .35, 0, so, .12); box(2.4, .8, .3, sm, 0, .75, -.42, so, .12); for (const s of [-1, 1]) box(.3, .7, .95, sm, s * 1.15, .45, 0, so, .12);
  mesh(new T.CylinderGeometry(1.7, 1.7, .03, 48), 0xb5303a, 0, .015, -.4, g); mesh(new T.CylinderGeometry(1.35, 1.35, .036, 48), 0xf1dfc0, 0, .018, -.4, g); const tb = g.table = grp(g, -.2, 0, -1.5); cyl(.55, .55, .07, 0x7a4a26, 0, .72, 0, tb); cyl(.07, .1, .7, 0x7a4a26, 0, .36, 0, tb); cyl(.3, .24, .04, 0xffffff, 0, .78, 0, tb); g.cookies = []; for (let i = 0; i < 9; i++) g.cookies.push(cookie(tb, Math.cos(i * 2.4) * .16, .81 + (i / 4 | 0) * .035, Math.sin(i * 2.4) * .16)); cyl(.06, .05, .18, mat(0xffffff, { roughness: .2 }), .38, .84, .1, tb);
  win(g, .15, 2.5, -3.9, 1.1, 1.4); pic(g, 3.6, 2.9, -3.92, .8, .6, '#f3c98b', '#c65b3c'); const st = grp(g, -4.4, 0, .5); for (let i = 0; i < 7; i++) box(1.3, .25 * (i + 1), .4, 0x8a5a32, .7, .125 * (i + 1), 1.5 - i * .4, st, .02);
  lights(g, [-4.4, 4.1, -3.8], [4.4, 4.1, -3.8], .5, 34); sun(g, 0xffe2b8, 2.1, 3.5, 7, 7, 7, 0, 1, -1); g.add(new T.HemisphereLight(0xffe6c9, 0x6a4a3a, 1.35)); g.sky = new T.Color(0x20303c); g.tick = t => { g.fire.forEach((c, i) => c.scale.set(1, 1 + .3 * Math.sin(t * 13 + i * 2), 1)); g.fl.intensity = 14 + 3 * Math.sin(t * 17); }; return g;
}
export function cookie(p, x, y, z) { const c = grp(p, x, y, z); cyl(.095, .095, .03, 0xc98a45, 0, 0, 0, c); for (let i = 0; i < 5; i++) ball(.016, 0x3a2012, Math.cos(i * 1.9) * .055, .015, Math.sin(i * 1.9) * .055, c); return c; }
export function drive() {
  const g = new T.Group(); mesh(new T.BoxGeometry(40, .1, 40), mat(0x3b3b47, { roughness: .6 }), 0, -.05, 0, g); mesh(new T.BoxGeometry(40, .14, 3), 0xd5deee, 0, .02, -4.2, g); for (let x = -14; x < 14; x += 2.4) box(1.2, .012, .14, 0xffd23a, x, .006, 1.6, g, 0);
  const b = grp(g, 0, 0, -3); box(12, 5, 4, 0xe9e1d3, 0, 2.5, -2, b, .05); box(12.3, .9, 4.4, 0xe0541e, 0, 4.8, -2, b, .08); box(12.1, .2, 4.5, snow, 0, 5.32, -2, b, .08); box(12.05, .7, 4.05, 0xe0541e, 0, .35, -2, b, .03); sign("CLUCK'N'GO", 5, .75, '#e0541e', '#fff6d8', 0, 4.8, .22, b, .9);
  mesh(new T.PlaneGeometry(2.6, 1.7), glow(0xf0b860, .45), 0, 2.35, .02, b); g.inside = grp(b, 0, 0, .0); for (const s of [-1, 1]) box(.14, 1.95, .3, 0x7a2a12, s * 1.35, 2.35, .1, b); box(2.9, .14, .3, 0x7a2a12, 0, 3.28, .1, b); box(3, .14, .75, 0xf7f3ea, 0, 1.47, .3, b); const m = grp(g, 3.4, 0, -1.8); m.rotation.y = -.35; cyl(.08, .08, 1.4, 0x333333, 0, .7, 0, m); box(1.7, 2, .16, 0x2a1a14, 0, 2.2, 0, m, .05); sign('MENU\nNUGGETS $5\nWINGS $7\nFRIES $3', 1.5, 1.8, '#2a1a14', '#ffd98a', 0, 2.2, .09, m, .9);
  lights(g, [-6, 5.6, -2.7], [6, 5.6, -2.7], .4, 40); skyline(g, -30, 12, 0, 60); sun(g, 0xa9bcff, 1.7, -5, 10, 9, 9, 0, 2, -1); pt(g, 0xffc873, 7, 0, 3, .4, 11); pt(g, 0xffa050, 8, 3, 4, 2, 11); g.add(new T.HemisphereLight(0x93a6ea, 0x57506a, 1.1)); g.sky = skyTex('#0b1238', '#233268', '#4a5596', 230); g.tick = flakes(g, 500, 16, 9, 14, 0, 1); return g;
}
export function kitchen() {
  const g = new T.Group(); room(g, wall('#ffe3b0', '#ffd99a'), floorTex('#d9a86a', '#cf9c5d', [2, 2])); const cb = mat(0xe2604f); for (let i = 0; i < 6; i++) { const x = -3.9 + i * 1.02; box(1, .95, .75, cb, x, .48, -3.5, g, .02); box(.05, .2, .05, 0xf7e3b5, x + .35, .65, -3.1, g); if (i !== 3 && i !== 2) { box(1, .9, .45, cb, x, 2.75, -3.7, g, .02); box(.05, .2, .05, 0xf7e3b5, x + .35, 2.5, -3.45, g); } } box(6.3, .09, .85, 0xfaf5ea, -1.35, 1, -3.5, g); box(.95, .03, .6, 0x222222, -1.9, 1.06, -3.5, g); box(1, .95, .77, 0xdfe4ea, -1.86, .48, -3.49, g, .03);
  g.win = win(g, -1.3, 2.55, -3.9, 1.7, 1.35, 0x9fdcff, .8); const fr = grp(g, 2.9, 0, -3.4); box(1.1, 2.4, .9, 0xf2f6fa, 0, 1.2, 0, fr, .1); box(.05, .6, .06, 0x9aa4ad, -.4, 1.7, .48, fr); box(1.12, .02, .92, 0x9aa4ad, 0, 1.2, .01, fr, 0); const t = g.table = grp(g, 1.1, 0, -.6); box(1.7, .08, 1, 0xa66a3a, 0, .8, 0, t, .03); for (const x of [-.7, .7]) for (const z of [-.4, .4]) cyl(.04, .04, .8, 0x8a5430, x, .4, z, t); pic(g, 4.0, 2.9, -3.92, .7, .5, '#bfe8d0', '#4a9a78'); mesh(new T.BoxGeometry(3, .02, 2), 0x3f8f9a, -1, .012, -.7, g);
  sun(g, 0xfff1d6, 3.0, 4, 7, 6, 7, 0, 1, -1); g.add(new T.HemisphereLight(0xffffff, 0xb08a60, 1.5)); g.sky = new T.Color(0xbfe6ff); return g;
}
export function garden() { // morning view of the house window from inside: giraffe outside
  const g = new T.Group(); const M = mat(0xffd99a); box(1.8, 6, .2, M, -2.05, 2, 0, g, 0); box(1.8, 6, .2, M, 2.05, 2, 0, g, 0); box(6, 1.3, .2, M, 0, .35, 0, g, 0); box(6, 2, .2, M, 0, 4.2, 0, g, 0); for (const s of [-1, 1]) { box(.12, 2.3, .3, 0xfaf5ea, s * 1.16, 2.1, .03, g); const c = cyl(.26, .36, 2.9, 0xc2312f, s * 1.4, 2.1, .22, g, 10); c.scale.z = .5; } box(2.4, .12, .4, 0xfaf5ea, 0, 1.02, .08, g); box(2.4, .12, .3, 0xfaf5ea, 0, 3.2, .03, g); cyl(.04, .04, 4, 0x8a5a2b, 0, 3.5, .28, g).rotation.z = PI / 2;
  mesh(new T.BoxGeometry(60, .1, 40), snow, 0, -.05, -20, g); for (let i = 0; i < 7; i++) tree(g, -9 + i * 3.1, -9 - (i % 3) * 2, 1.5, false); [[-6, 0xd9836b], [1, 0x7ea6c9], [8, 0xe0b66f]].forEach(([x, c]) => { box(4, 3, 3, c, x, 1.5, -16, g); const r = cone(3.4, 2, snow, x, 4, -16, g, 4); r.rotation.y = PI / 4; for (const q of [-1, 1]) box(.7, .8, .1, 0xfff3c4, x + q, 1.7, -14.47, g); });
  sun(g, 0xfff1d6, 3.0, 4, 8, 6, 8, 0, 2, -1); g.add(new T.HemisphereLight(0xe4f2ff, 0xcfd8e8, 1.6)); g.sky = skyTex('#6fb9f0', '#a9daf7', '#f7ead2', 0); g.tick = flakes(g, 250, 14, 8, 8, 0, -5); return g;
}
