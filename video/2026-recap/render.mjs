// node render.mjs <fonts dir (@fontsource)> <out dir> [times,comma,separated]   → stills, or the full silent video
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), [fonts, outDir, only] = process.argv.slice(2);
const FPS = 30, SECS = 21, SUB = 12, SHUTTER = .55, WORKERS = 4; // SUB samples per frame are averaged into motion blur
// whips and spins get all SUB samples; calmer frames draw 3 and repeat them, which renders much faster
const FAST = [[3.95, 4.7], [4.95, 5.35], [5.55, 6.35], [6.7, 7.05], [7.25, 7.62], [7.75, 8.15], [8.28, 8.6], [8.7, 9.1], [9.28, 9.7], [9.88, 10.3], [10.4, 10.82], [11.15, 11.48], [11.6, 11.92], [12.05, 12.38], [12.53, 12.86], [13.05, 13.5], [13.7, 14.05], [14.22, 14.58], [14.75, 15.05], [15.2, 15.65], [15.72, 16.18], [16.27, 16.73], [16.77, 17.23], [17.65, 18.05], [18.18, 18.58], [18.68, 19.08], [19.15, 19.55], [19.62, 20.12], [20.35, 20.6]];
const mime = { '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2', '.woff': 'font/woff' };
const srv = http.createServer((q, s) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/fonts/') ? path.join(fonts, u.slice(7)) : path.join(root, u); fs.readFile(f, (e, d) => e ? s.writeHead(404).end() : s.writeHead(200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }).end(d)); }).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r));
fs.mkdirSync(outDir, { recursive: true });
const br = await chromium.launch();
const open = async () => { const p = await br.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => { console.error('PAGE', e.message); process.exit(1); }); await p.goto(`http://127.0.0.1:${srv.address().port}/video/2026-recap/recap.html?render`); await p.waitForFunction('window.ready', null, { timeout: 120000 }); return p; };
const shot = async (p, t) => { await p.evaluate(t => new Promise(r => { seek(t); requestAnimationFrame(() => r()); }), t); return p.screenshot({ type: 'jpeg', quality: 93 }); };
if (only) { const p = await open(); for (const t of only.split(',')) fs.writeFileSync(path.join(outDir, `t${(+t).toFixed(2).padStart(5, '0')}.jpg`), await shot(p, +t)); }
else {
  const n = FPS * SECS, per = Math.ceil(n / WORKERS);
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const p = await open(), ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS * SUB), '-i', '-', '-vf', `tmix=frames=${SUB}:weights='${Array(SUB).fill(1).join(' ')}',select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/${FPS}/TB`, '-r', String(FPS), '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', path.join(outDir, `part${w}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = w * per; f < Math.min(n, (w + 1) * per); f++) { const q = FAST.some(([a, b]) => f / FPS >= a - 1 / FPS && f / FPS <= b) ? SUB : 3;
      for (let s = 0; s < q; s++) { const jpg = await shot(p, (f + s / q * SHUTTER) / FPS); for (let k = 0; k < SUB / q; k++) if (!ff.stdin.write(jpg)) await new Promise(r => ff.stdin.once('drain', r)); } if (f % 30 === 0) console.log(w, f); }
    ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r())); }));
  fs.writeFileSync(path.join(outDir, 'list.txt'), Array.from({ length: WORKERS }, (_, w) => `file 'part${w}.mp4'`).join('\n'));
}
await br.close(); srv.close();
