---
name: wire-states
description: Menulis state tiap case sebuah layar prototipe beserta alamatnya - satu objek state dan satu fungsi render per layar, dengan ?state=<nama> untuk tiap case. Dipakai /develop-tiket. Use when asked to add states to a prototype screen; kata kunci - state layar, kosong memuat berhasil gagal offline, alamat state.
---
**Bidang:** mockup dan prototipe · **Alat:** vanilla JS · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Lima aturan bentuk), dan `prototypes/shared/state.js` di repo prototipe (komentar di kepala berkas menjelaskan API).

## Langkah
1. Di `<layar>.js`, **satu** panggilan `Proto.layar({...})`:
   ```js
   Proto.layar({
     states: ['kosong', 'memuat', 'berhasil', 'gagal', 'offline'],  // sama persis dengan tiket.json
     awal: 'kosong',
     buat: function (nama) { /* state awal untuk case ini */ return { daftar: nama === 'berhasil' ? DATA.daftar : [] }; },
     render: function (state) { /* satu-satunya tempat DOM diubah */ }
   });
   ```
2. **`buat(nama)`** mengembalikan objek state lengkap untuk tiap case, diisi dari `window.PROTO_DATA` (`data/contoh.js`), sehingga membuka `?state=gagal` langsung menampilkan layar seperti aslinya, tanpa harus mengklik dulu.
3. **`render(state)`** memetakan state ke DOM: `hidden`, `disabled`, `aria-*`, `textContent`, `value`. Tidak membuat keputusan alur, tidak memanggil `Proto.ke`.
4. Teks dari data ditulis dengan `textContent` (bukan `innerHTML`). Daftar dibangun dari `<template>` di HTML.
5. Tiap state di `rencana.md` ada di `states` **dan** di `tiket.json` layar itu; `test-states` gagal bila berbeda. State khas tiket diberi nama yang menjelaskan keadaannya (`terkunci`, `sebagian-terisi`).
6. State `memuat` punya teks status (`role="status"`); `gagal` dan `offline` punya penjelasan dan jalan keluar (`docs/pola.html`).
7. Uji: `node tools/test-states.cjs <KODE>`; lalu buka `?state=tidak-ada`: layar jatuh ke state awal.
8. Commit `design: <KODE> state layar <id>`, push.

## Keluaran
Tiap case punya alamat `prototypes/<KODE>/<layar>.html?state=<nama>` yang bisa ditautkan di tiket, dokumen, dan uji.

## Tidak boleh
Lebih dari satu objek state per layar; variabel global lain yang menyimpan keadaan tampilan. Mengubah DOM di luar `render`.
