#!/usr/bin/env node
// Ambil screenshot halaman web yang berjalan (aplikasi web produksi/staging) seukuran frame, untuk dibandingkan
// dengan prototipe dan mockup. Hanya membuka dan memotret: tidak mengisi form, tidak login.
//
// Pakai: node tools/capture.cjs URL --out berkas.png [--lebar 1440 --tinggi 900] [--penuh]
const path = require('path');
const fs = require('fs');
const { buka, args } = require('./lib/common.cjs');

(async () => {
  const a = args(process.argv.slice(2), ['penuh']);
  if (a._.length !== 1 || !a.out) { console.error('Pakai: capture.cjs URL --out berkas.png [--lebar N --tinggi N] [--penuh]'); process.exit(2); }
  const browser = await buka();
  const page = await browser.newPage({ viewport: { width: parseInt(a.lebar || '1440', 10), height: parseInt(a.tinggi || '900', 10) }, reducedMotion: 'reduce' });
  try {
    await page.goto(a._[0], { waitUntil: 'networkidle', timeout: 30000 });
    fs.mkdirSync(path.dirname(path.resolve(a.out)), { recursive: true });
    await page.screenshot({ path: a.out, fullPage: !!a.penuh });
    console.log(`capture: ${a.out} (${await page.title()})`);
  } catch (e) {
    console.error('capture: gagal: ' + e.message.split('\n')[0]);
    process.exitCode = 1;
  }
  await browser.close();
})();
