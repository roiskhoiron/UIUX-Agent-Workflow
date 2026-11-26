#!/usr/bin/env node
// Bandingkan screenshot mockup dengan screenshot prototipe, piksel demi piksel, dan tulis gambar selisih.
// Alat ini hanya MENGUKUR. Keputusan mengikuti toleransi di skill sync-mockup: struktur, teks, dan token harus sama;
// selisih render huruf diabaikan; sisanya diputuskan Lead UI/UX.
//
// Pakai:
//   node tools/compare-shots.cjs A.png B.png [--out selisih.png]
//   node tools/compare-shots.cjs --mockup DIR --prototipe DIR [--out DIR]     cocokkan berdasarkan nama berkas
// Opsi: --ambang 0.02   bagian piksel berbeda yang masih dianggap sama (default 2%)
//       --toleransi 32  beda kanal warna (0-255) yang diabaikan per piksel (anti-alias huruf)
// Gambar dengan ukuran berbeda dilaporkan sebagai "ukuran-beda" (mockup harus diekspor 1x seukuran frame).
// Keluar 1 bila ada pasangan di atas ambang atau tanpa pasangan.
const fs = require('fs');
const path = require('path');
const { buka, args } = require('./lib/common.cjs');

async function banding(page, fileA, fileB, toleransi) {
  const url = (f) => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
  return page.evaluate(async ({ a, b, tol }) => {
    const muat = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('gambar rusak')); i.src = src; });
    const [ia, ib] = await Promise.all([muat(a), muat(b)]);
    const ukuran = { a: [ia.width, ia.height], b: [ib.width, ib.height] };
    if (ia.width !== ib.width || ia.height !== ib.height) return { status: 'ukuran-beda', ukuran };
    const w = ia.width, h = ia.height;
    const px = (img) => { const c = new OffscreenCanvas(w, h); const x = c.getContext('2d'); x.drawImage(img, 0, 0); return x.getImageData(0, 0, w, h); };
    const da = px(ia), db = px(ib);
    const c = new OffscreenCanvas(w, h); const x = c.getContext('2d');
    const out = x.createImageData(w, h);
    let beda = 0, kiri = w, atas = h, kanan = -1, bawah = -1;
    for (let i = 0; i < da.data.length; i += 4) {
      const d = Math.max(Math.abs(da.data[i] - db.data[i]), Math.abs(da.data[i + 1] - db.data[i + 1]), Math.abs(da.data[i + 2] - db.data[i + 2]));
      if (d > tol) {
        beda++; out.data[i] = 220; out.data[i + 1] = 30; out.data[i + 2] = 30; out.data[i + 3] = 255;
        const p = i / 4, cx = p % w, cy = (p - cx) / w;
        if (cx < kiri) kiri = cx; if (cx > kanan) kanan = cx; if (cy < atas) atas = cy; if (cy > bawah) bawah = cy;
      } else {
        const g = (db.data[i] + db.data[i + 1] + db.data[i + 2]) / 3;
        out.data[i] = out.data[i + 1] = out.data[i + 2] = 255 - (255 - g) * 0.25; out.data[i + 3] = 255;
      }
    }
    x.putImageData(out, 0, 0);
    const blob = await c.convertToBlob({ type: 'image/png' });
    const buf = new Uint8Array(await blob.arrayBuffer());
    let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
    return { status: 'ok', ukuran, rasio: beda / (w * h), kotak: beda ? { x: kiri, y: atas, lebar: kanan - kiri + 1, tinggi: bawah - atas + 1 } : null, png: btoa(bin) };
  }, { a: url(fileA), b: url(fileB), tol: toleransi });
}

(async () => {
  const a = args(process.argv.slice(2));
  const ambang = parseFloat(a.ambang || '0.02');
  const toleransi = parseInt(a.toleransi || '32', 10);
  let pasangan = [];
  const hasil = [];
  if (a.mockup && a.prototipe) {
    const png = (d) => fs.readdirSync(d).filter((f) => f.endsWith('.png')).sort();
    const A = png(a.mockup), B = new Set(png(a.prototipe));
    for (const f of A) {
      if (B.has(f)) pasangan.push({ nama: f, a: path.join(a.mockup, f), b: path.join(a.prototipe, f), out: a.out ? path.join(a.out, f) : null });
      else hasil.push({ nama: f, status: 'tanpa-prototipe' });
      B.delete(f);
    }
    for (const f of B) hasil.push({ nama: f, status: 'tanpa-mockup' });
  } else if (a._.length === 2) {
    pasangan = [{ nama: path.basename(a._[1]), a: a._[0], b: a._[1], out: a.out || null }];
  } else {
    console.error('Pakai: compare-shots.cjs A.png B.png [--out selisih.png] | --mockup DIR --prototipe DIR [--out DIR]');
    process.exit(2);
  }
  for (const p of pasangan) for (const f of [p.a, p.b]) if (!fs.existsSync(f)) { console.error('compare-shots: berkas tidak ada: ' + f); process.exit(2); }

  const browser = await buka();
  const page = await browser.newPage();
  for (const p of pasangan) {
    const r = await banding(page, p.a, p.b, toleransi);
    if (r.status === 'ok') {
      if (p.out && r.rasio > 0) { fs.mkdirSync(path.dirname(path.resolve(p.out)), { recursive: true }); fs.writeFileSync(p.out, Buffer.from(r.png, 'base64')); }
      hasil.push({ nama: p.nama, status: r.rasio <= ambang ? 'sama' : 'beda', rasio: +r.rasio.toFixed(5), kotak: r.kotak, selisih: p.out && r.rasio > 0 ? p.out : null });
    } else hasil.push({ nama: p.nama, status: r.status, ukuran: r.ukuran });
  }
  await browser.close();

  hasil.sort((x, y) => x.nama.localeCompare(y.nama));
  for (const h of hasil) {
    const rinci = h.status === 'ukuran-beda' ? ` mockup ${h.ukuran.a.join('×')} vs prototipe ${h.ukuran.b.join('×')}`
      : h.rasio !== undefined ? ` ${(h.rasio * 100).toFixed(2)}% piksel berbeda${h.kotak ? ` · area x${h.kotak.x} y${h.kotak.y} ${h.kotak.lebar}×${h.kotak.tinggi}` : ''}` : '';
    console.log(`${h.status.padEnd(16)} ${h.nama}${rinci}`);
  }
  if (a.out && a.mockup) { fs.mkdirSync(a.out, { recursive: true }); fs.writeFileSync(path.join(a.out, 'hasil.json'), JSON.stringify(hasil, null, 2)); }
  const buruk = hasil.filter((h) => h.status !== 'sama');
  console.log(`\ncompare-shots: ${hasil.length - buruk.length}/${hasil.length} sama (ambang ${(ambang * 100).toFixed(1)}%, toleransi kanal ${toleransi})`);
  process.exit(buruk.length ? 1 : 0);
})();
