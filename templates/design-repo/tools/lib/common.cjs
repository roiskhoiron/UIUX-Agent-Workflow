// Bantuan bersama alat Playwright: server statis kecil, pembaca tiket.json, dan pemuat Playwright.
const fs = require('fs');
const http = require('http');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const MIME = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.svg': 'image/svg+xml', '.webp': 'image/webp', '.woff2': 'font/woff2', '.md': 'text/markdown; charset=utf-8',
};

// Server hanya-baca untuk akar repo, di port bebas (0) pada 127.0.0.1. Tidak perlu kunci port.
function serve(root = ROOT) {
  const server = http.createServer((req, res) => {
    let rel;
    try { rel = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch { rel = '/'; }
    let file = path.normalize(path.join(root, rel));
    if (file !== root && !file.startsWith(root + path.sep)) { res.writeHead(403); return res.end(); }
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
    fs.readFile(file, (err, buf) => {
      if (err) { res.writeHead(404); return res.end('tidak ada'); }
      res.writeHead(200, { 'content-type': MIME[path.extname(file)] || 'application/octet-stream' });
      res.end(buf);
    });
  });
  return new Promise((resolve) => server.listen(0, '127.0.0.1', () => {
    resolve({ url: `http://127.0.0.1:${server.address().port}/`, close: () => new Promise((r) => server.close(r)) });
  }));
}

function bacaTiket(kode) {
  const file = path.join(ROOT, 'prototypes', kode, 'tiket.json');
  if (!fs.existsSync(file)) throw new Error(`prototypes/${kode}/tiket.json tidak ada`);
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function semuaKode() {
  const dir = path.join(ROOT, 'prototypes');
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter((d) => fs.existsSync(path.join(dir, d, 'tiket.json'))).sort();
}

// [{kode, layar, state, rel}] untuk semua state tiket
function daftarState(t) {
  return t.layar.flatMap((l) => l.state.map((s) => ({
    kode: t.kode, layar: l.id, state: s, rel: `prototypes/${t.kode}/${l.id}.html?state=${s}`,
  })));
}

function playwright() {
  try { return require('playwright'); } catch (e) {
    console.error('Playwright tidak ditemukan. Jalankan: npm install && npx playwright install chromium');
    process.exit(2);
  }
}

// Chromium headless; pesan yang jelas bila browser belum terpasang.
async function buka() {
  const { chromium } = playwright();
  try { return await chromium.launch(); } catch (e) {
    console.error('Chromium untuk Playwright belum terpasang. Jalankan: npx playwright install chromium\n  (' + e.message.split('\n')[0] + ')');
    process.exit(2);
  }
}

// argumen: posisi + --kunci nilai / --bendera
function args(argv, bendera = []) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) { out._.push(a); continue; }
    const k = a.slice(2);
    if (bendera.includes(k)) out[k] = true;
    else out[k] = argv[++i];
  }
  return out;
}

module.exports = { ROOT, serve, bacaTiket, semuaKode, daftarState, playwright, buka, args };
