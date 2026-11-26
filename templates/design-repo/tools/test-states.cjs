#!/usr/bin/env node
// Buka tiap alamat state dengan Playwright, pastikan state benar-benar terpasang dan tidak ada error,
// lalu ambil screenshot frame-nya.
//
// Pakai: node tools/test-states.cjs [KODE...] [--out DIR] [--base URL]
//   tanpa KODE   semua tiket di prototypes/
//   --out DIR    folder screenshot + hasil.json (default: laporan-uji/states)
//   --datar      (satu KODE) screenshot langsung di <out>/<layar>--<state>.png, hasil.json ke laporan-uji/states/<KODE>.json;
//                dipakai untuk mengisi docs/tickets/<KODE>/img
//   --base URL   uji situs yang sudah terbit (pratinjau atau GitHub Pages) alih-alih server lokal
// Screenshot: <out>/<KODE>/<layar>--<state>.png (hanya isi frame, bilah state disembunyikan).
// Keluar 1 bila ada state yang gagal.
const fs = require('fs');
const path = require('path');
const { ROOT, serve, bacaTiket, semuaKode, daftarState, buka, args } = require('./lib/common.cjs');

(async () => {
  const a = args(process.argv.slice(2), ['datar']);
  const kodes = a._.length ? a._ : semuaKode();
  const out = path.resolve(a.out || path.join(ROOT, 'laporan-uji', 'states'));
  if (!kodes.length) { console.log('test-states: tidak ada tiket di prototypes/'); return; }
  if (a.datar && kodes.length !== 1) { console.error('test-states: --datar hanya untuk satu KODE'); process.exit(2); }
  const folder = (kode) => (a.datar ? out : path.join(out, kode));

  let tikets;
  try { tikets = kodes.map(bacaTiket); } catch (e) { console.error('test-states: ' + e.message); process.exit(2); }

  const server = a.base ? null : await serve();
  const base = (a.base || server.url).replace(/\/?$/, '/');
  const browser = await buka();
  const hasil = [];

  for (const t of tikets) {
    fs.mkdirSync(folder(t.kode), { recursive: true });
    const ctx = await browser.newContext({
      viewport: { width: Math.max(t.frame.lebar + 80, 480), height: t.frame.tinggi + 160 },
      reducedMotion: 'reduce',
    });
    for (const s of daftarState(t)) {
      const page = await ctx.newPage();
      const masalah = [];
      page.on('console', (m) => { if (m.type() === 'error') masalah.push('console: ' + m.text()); });
      page.on('pageerror', (e) => masalah.push('error skrip: ' + e.message));
      page.on('requestfailed', (r) => masalah.push('gagal memuat: ' + r.url().replace(base, '')));
      page.on('response', (r) => { if (r.status() >= 400) masalah.push(`HTTP ${r.status()}: ` + r.url().replace(base, '')); });
      const url = base + s.rel + '&bar=0&tunda=0';
      try {
        await page.goto(url, { waitUntil: 'load' });
        const info = await page.evaluate(() => {
          const f = document.querySelector('.frame');
          const r = f ? f.getBoundingClientRect() : null;
          return {
            state: document.documentElement.dataset.state || null,
            takDikenal: document.documentElement.dataset.stateTakDikenal || null,
            frame: r ? { lebar: Math.round(r.width), tinggi: Math.round(r.height) } : null,
            terlihat: f ? [...f.querySelectorAll('*')].some((el) => el.children.length === 0 && el.textContent.trim() && el.getClientRects().length) : false,
            terdaftar: window.Proto ? window.Proto.states : null,
          };
        });
        if (info.takDikenal) masalah.push(`state '${s.state}' ada di tiket.json tetapi tidak dikenal layar (Proto.layar states)`);
        else if (info.state !== s.state) masalah.push(`state terpasang '${info.state}', seharusnya '${s.state}'`);
        if (!info.frame) masalah.push('elemen .frame tidak ada');
        else if (info.frame.lebar !== t.frame.lebar || info.frame.tinggi !== t.frame.tinggi) {
          masalah.push(`ukuran frame ${info.frame.lebar}×${info.frame.tinggi}, seharusnya ${t.frame.lebar}×${t.frame.tinggi}`);
        }
        if (info.frame && !info.terlihat) masalah.push('frame kosong: tidak ada teks yang tampil di state ini');
        if (info.terdaftar) {
          const l = t.layar.find((x) => x.id === s.layar);
          const liar = info.terdaftar.filter((x) => !l.state.includes(x));
          if (liar.length && s.state === l.state[0]) masalah.push(`state di layar tetapi tidak di tiket.json: ${liar.join(', ')}`);
        }
        const file = path.join(folder(t.kode), `${s.layar}--${s.state}.png`);
        const frame = page.locator('.frame');
        if (await frame.count()) await frame.screenshot({ path: file });
        hasil.push({ ...s, url: s.rel, lulus: masalah.length === 0, masalah, screenshot: path.relative(out, file) });
      } catch (e) {
        hasil.push({ ...s, url: s.rel, lulus: false, masalah: [...masalah, 'tidak bisa dibuka: ' + e.message.split('\n')[0]] });
      }
      await page.close();
    }
    await ctx.close();
  }

  await browser.close();
  if (server) await server.close();
  const fileHasil = a.datar ? path.join(ROOT, 'laporan-uji', 'states', kodes[0] + '.json') : path.join(out, 'hasil.json');
  fs.mkdirSync(path.dirname(fileHasil), { recursive: true });
  fs.writeFileSync(fileHasil, JSON.stringify(hasil, null, 2));
  const gagal = hasil.filter((h) => !h.lulus);
  for (const h of hasil) {
    console.log(`${h.lulus ? 'ok   ' : 'GAGAL'} ${h.kode} ${h.layar}?state=${h.state}`);
    for (const m of h.masalah) console.log('        ' + m);
  }
  console.log(`\ntest-states: ${hasil.length - gagal.length}/${hasil.length} state lulus · screenshot di ${path.relative(process.cwd(), out) || '.'}`);
  process.exit(gagal.length ? 1 : 0);
})();
