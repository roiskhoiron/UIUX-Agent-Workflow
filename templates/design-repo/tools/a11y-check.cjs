#!/usr/bin/env node
// Pemeriksaan aksesibilitas dasar pada tiap state (WCAG 2.2 AA, sebagian yang bisa diperiksa mesin):
//   1.4.3  kontras teks 4,5:1 (teks besar 3:1)        4.1.2  nama elemen interaktif
//   1.1.1  alt gambar                                 3.3.2  label kolom isian
//   2.5.8  ukuran target minimal 24×24 px CSS         2.4.3  urutan fokus (tabindex positif, urutan Tab)
//   3.1.1  atribut lang                               2.4.2  judul halaman
// Ini saringan awal, BUKAN audit penuh: pembaca layar, makna, dan alur tetap diperiksa manusia.
// Bila paket @axe-core/playwright terpasang, hasil axe ikut digabung.
//
// Pakai: node tools/a11y-check.cjs [KODE...] [--out DIR] [--base URL] [--url URL]
//   --url URL   periksa satu halaman apa saja (mis. aplikasi web yang berjalan, untuk /audit-issue)
// Keluar 1 bila ada temuan.
const fs = require('fs');
const path = require('path');
const { ROOT, serve, bacaTiket, semuaKode, daftarState, buka, args } = require('./lib/common.cjs');

function periksaDiHalaman(akar) {
  const scope = document.querySelector(akar) || document.body;
  const temuan = [];
  const sel = (el) => {
    if (el.id) return '#' + el.id;
    const kelas = (el.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.');
    return el.tagName.toLowerCase() + (kelas ? '.' + kelas : '');
  };
  const tampil = (el) => {
    if (!el.getClientRects().length) return false;
    const cs = getComputedStyle(el);
    return cs.visibility !== 'hidden' && cs.display !== 'none' && !el.closest('[aria-hidden="true"]');
  };
  const rgba = (s) => {
    const m = s.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[,\s/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const campur = (atas, bawah) => ({
    r: atas.r * atas.a + bawah.r * (1 - atas.a), g: atas.g * atas.a + bawah.g * (1 - atas.a),
    b: atas.b * atas.a + bawah.b * (1 - atas.a), a: 1,
  });
  const latar = (el) => {
    const lapis = [];
    for (let n = el; n; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage && cs.backgroundImage !== 'none') return null; // gambar/gradien: tidak bisa dihitung
      const c = rgba(cs.backgroundColor);
      if (c && c.a > 0) { lapis.push(c); if (c.a === 1) break; }
    }
    let hasil = { r: 255, g: 255, b: 255, a: 1 };
    for (const c of lapis.reverse()) hasil = campur(c, hasil);
    return hasil;
  };
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };

  // 1.4.3 kontras
  const sudah = new Set();
  const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const el = n.parentElement;
    if (!n.textContent.trim() || !el || sudah.has(el) || !tampil(el)) continue;
    sudah.add(el);
    if (el.closest('[disabled], [aria-disabled="true"]')) continue; // komponen nonaktif dikecualikan WCAG
    const cs = getComputedStyle(el);
    const bg = latar(el);
    const fgAsli = rgba(cs.color);
    if (!bg || !fgAsli) continue;
    const fg = campur(fgAsli, bg);
    const [a, b] = [lum(fg), lum(bg)].sort((x, y) => y - x);
    const rasio = (a + 0.05) / (b + 0.05);
    const px = parseFloat(cs.fontSize);
    const tebal = parseInt(cs.fontWeight, 10) >= 700;
    const batas = px >= 24 || (px >= 18.66 && tebal) ? 3 : 4.5;
    if (rasio < batas) {
      temuan.push({ aturan: 'kontras', wcag: '1.4.3', elemen: sel(el), pesan: `kontras ${rasio.toFixed(2)}:1 di bawah ${batas}:1`, teks: n.textContent.trim().slice(0, 40) });
    }
  }

  // 4.1.2 nama, 3.3.2 label, 2.5.8 ukuran target
  const nama = (el) => {
    const lb = el.getAttribute('aria-labelledby');
    if (lb) return lb.split(/\s+/).map((id) => (document.getElementById(id) || {}).textContent || '').join(' ').trim();
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label').trim();
    if (el.labels && el.labels.length) return [...el.labels].map((l) => l.textContent).join(' ').trim();
    if (el.tagName === 'INPUT' && ['submit', 'button', 'reset'].includes(el.type)) return (el.value || '').trim();
    const img = el.querySelector('img[alt]');
    return (el.textContent || '').trim() || (img ? img.alt.trim() : '') || (el.getAttribute('title') || '').trim();
  };
  const interaktif = scope.querySelectorAll('a[href], button, input:not([type="hidden"]), select, textarea, [role="button"], [role="link"], [role="checkbox"], [role="switch"], [role="tab"], [tabindex]:not([tabindex="-1"])');
  for (const el of interaktif) {
    if (!tampil(el)) continue;
    if (!nama(el)) {
      const kolom = ['INPUT', 'SELECT', 'TEXTAREA'].includes(el.tagName);
      temuan.push({ aturan: kolom ? 'label' : 'nama', wcag: kolom ? '3.3.2' : '4.1.2', elemen: sel(el), pesan: kolom ? 'kolom isian tanpa label' : 'elemen interaktif tanpa nama yang terbaca' });
    }
    const r = el.getBoundingClientRect();
    const dalamKalimat = el.tagName === 'A' && getComputedStyle(el).display === 'inline' && el.parentElement && el.parentElement.textContent.trim() !== el.textContent.trim();
    if (!dalamKalimat && (r.width < 24 || r.height < 24)) {
      temuan.push({ aturan: 'ukuran-target', wcag: '2.5.8', elemen: sel(el), pesan: `target ${Math.round(r.width)}×${Math.round(r.height)} px, minimal 24×24` });
    }
    const ti = parseInt(el.getAttribute('tabindex') || '0', 10);
    if (ti > 0) temuan.push({ aturan: 'urutan-fokus', wcag: '2.4.3', elemen: sel(el), pesan: `tabindex=${ti} mengubah urutan fokus; pakai urutan DOM` });
  }

  // 1.1.1 alt
  for (const img of scope.querySelectorAll('img')) {
    if (tampil(img) && !img.hasAttribute('alt')) temuan.push({ aturan: 'alt', wcag: '1.1.1', elemen: sel(img), pesan: 'gambar tanpa atribut alt (hiasan: alt="")' });
  }
  // 3.1.1, 2.4.2
  if (!document.documentElement.getAttribute('lang')) temuan.push({ aturan: 'lang', wcag: '3.1.1', elemen: 'html', pesan: 'atribut lang kosong' });
  if (!document.title.trim()) temuan.push({ aturan: 'judul', wcag: '2.4.2', elemen: 'title', pesan: 'judul halaman kosong' });
  return temuan;
}

// 2.4.3: tekan Tab berulang; urutan fokus harus mengikuti urutan baca (atas ke bawah, lalu kiri ke kanan per baris)
async function urutanFokus(page, akar) {
  const urutan = [];
  await page.evaluate(() => { if (document.activeElement) document.activeElement.blur(); });
  for (let i = 0; i < 40; i++) {
    await page.keyboard.press('Tab');
    const info = await page.evaluate((a) => {
      const el = document.activeElement;
      const scope = document.querySelector(a);
      if (!el || el === document.body) return null;
      if (!el.dataset.a11yKe) el.dataset.a11yKe = String(Date.now()) + Math.random();
      const r = el.getBoundingClientRect();
      return { id: el.dataset.a11yKe, dalam: !scope || scope.contains(el), y: Math.round(r.top), x: Math.round(r.left),
        elemen: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/)[0] : '') };
    }, akar);
    if (!info || urutan.some((u) => u.id === info.id)) break;
    if (info.dalam) urutan.push(info);
  }
  const temuan = [];
  for (let i = 1; i < urutan.length; i++) {
    if (urutan[i].y < urutan[i - 1].y - 8) {
      temuan.push({ aturan: 'urutan-fokus', wcag: '2.4.3', elemen: urutan[i].elemen, pesan: `fokus melompat ke atas setelah ${urutan[i - 1].elemen}` });
    }
  }
  return { urutan: urutan.map((u) => u.elemen), temuan };
}

async function axe(page) {
  let Axe;
  try { Axe = require('@axe-core/playwright').default; } catch { return null; }
  const r = await new Axe({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag22aa']).analyze();
  return r.violations.flatMap((v) => v.nodes.map((n) => ({
    aturan: 'axe:' + v.id, wcag: (v.tags.find((t) => /^wcag\d{3,}$/.test(t)) || '').replace('wcag', '').split('').join('.'),
    elemen: n.target.join(' '), pesan: v.help,
  })));
}

(async () => {
  const a = args(process.argv.slice(2));
  const out = path.resolve(a.out || path.join(ROOT, 'laporan-uji', 'a11y'));
  let target;
  let server = null;
  if (a.url) {
    target = [{ kode: '-', layar: a.url, state: '-', url: a.url, akar: 'body' }];
  } else {
    const kodes = a._.length ? a._ : semuaKode();
    let tikets;
    try { tikets = kodes.map(bacaTiket); } catch (e) { console.error('a11y-check: ' + e.message); process.exit(2); }
    if (!a.base) server = await serve();
    const base = (a.base || server.url).replace(/\/?$/, '/');
    target = tikets.flatMap(daftarState).map((s) => ({ ...s, url: base + s.rel + '&bar=0&tunda=0', akar: '.frame' }));
  }
  if (!target.length) { console.log('a11y-check: tidak ada yang diperiksa'); return; }

  const browser = await buka();
  const page = await browser.newPage({ reducedMotion: 'reduce' });
  const hasil = [];
  let pakaiAxe = false;
  for (const t of target) {
    const baris = { kode: t.kode, layar: t.layar, state: t.state, temuan: [], urutanFokus: [] };
    try {
      await page.goto(t.url, { waitUntil: 'load' });
      baris.temuan = await page.evaluate(periksaDiHalaman, t.akar);
      const f = await urutanFokus(page, t.akar);
      baris.urutanFokus = f.urutan;
      baris.temuan.push(...f.temuan);
      const ax = await axe(page);
      if (ax) { pakaiAxe = true; baris.temuan.push(...ax); }
    } catch (e) {
      baris.temuan.push({ aturan: 'buka', wcag: '-', elemen: '-', pesan: 'tidak bisa dibuka: ' + e.message.split('\n')[0] });
    }
    hasil.push(baris);
  }
  await browser.close();
  if (server) await server.close();

  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(path.join(out, 'hasil.json'), JSON.stringify(hasil, null, 2));
  let n = 0;
  for (const h of hasil) {
    const label = h.kode === '-' ? h.layar : `${h.kode} ${h.layar}?state=${h.state}`;
    console.log(`${h.temuan.length ? 'TEMUAN' : 'ok    '} ${label}`);
    for (const t of h.temuan) { n++; console.log(`         [${t.wcag}] ${t.aturan} · ${t.elemen} · ${t.pesan}${t.teks ? ` ("${t.teks}")` : ''}`); }
  }
  console.log(`\na11y-check: ${n} temuan di ${hasil.length} halaman${pakaiAxe ? ' (termasuk axe)' : ''}. Saringan mesin saja; pembaca layar dan alur tetap diperiksa manusia.`);
  process.exit(n ? 1 : 0);
})();
