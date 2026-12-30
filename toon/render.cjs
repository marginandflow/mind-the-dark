// Usage: node render.cjs <workdir> [--t 1.2,3.4 | --mid] [--part i/n] [--show blocktown/show] ; writes <workdir>/frames/*.jpg
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.resolve(process.argv[2]), arg = n => { const i = process.argv.indexOf(n); return i < 0 ? null : process.argv[i + 1] || true; }, FPS = 30;
const mime = { '.js': 'text/javascript', '.html': 'text/html', '.json': 'application/json', '.woff2': 'font/woff2' };
(async () => {
  fs.mkdirSync(dir + '/frames', { recursive: true });
  const srv = http.createServer((q, s) => { // local only; code from here, node_modules and out/ from the workdir
    const u = path.normalize(decodeURIComponent(q.url.split('?')[0]));
    if (q.method === 'POST') { const w = fs.createWriteStream(dir + '/frames/' + path.basename(u)); q.pipe(w); w.on('finish', () => s.end('ok')); return; }
    const f = /^\/(node_modules|out)\//.test(u) ? dir + u : __dirname + u; fs.readFile(f, (e, b) => { if (e) { s.statusCode = 404; return s.end(); } s.setHeader('content-type', mime[path.extname(f)] || 'application/octet-stream'); s.end(b); });
  }).listen(0, '127.0.0.1'); await new Promise(r => srv.on('listening', r));
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage(); let bad = 0;
  p.on('pageerror', e => { console.log('ERR', e.message); bad = 1; }); p.on('console', m => { if (m.type() === 'error') { console.log(m.text()); } });
  const base = `http://127.0.0.1:${srv.address().port}`; await p.goto(base + '/index.html' + (arg('--show') ? '?show=' + arg('--show') : '')); await p.waitForFunction('window.ready', null, { timeout: 60000 });
  const tl = await p.evaluate('tl'); let jobs;
  if (process.argv.includes('--mid')) jobs = tl.shots.map((s, i) => [s.t + (s.e - s.t) * .6, `mid_${String(i).padStart(2, '0')}.jpg`]);
  else if (arg('--t')) jobs = arg('--t').split(',').map(t => [+t, `t_${t}.jpg`]);
  else jobs = Array.from({ length: Math.ceil(tl.dur * FPS) }, (_, i) => [i / FPS, `f_${String(i).padStart(5, '0')}.jpg`]);
  if (arg('--part')) { const [i, n] = arg('--part').split('/').map(Number); const L = Math.ceil(jobs.length / n); jobs = jobs.slice(i * L, (i + 1) * L); }
  jobs = jobs.filter(j => !j[1].startsWith('f_') || !fs.existsSync(dir + '/frames/' + j[1]));
  const t0 = Date.now(); for (const [t, f] of jobs) if (!await p.evaluate(([t, u]) => frame(t, u), [t, base + '/' + f])) bad = 1;
  console.log(jobs.length, 'frames', ((Date.now() - t0) / jobs.length | 0) + ' ms each'); await b.close(); srv.close(); process.exit(bad);
})();
