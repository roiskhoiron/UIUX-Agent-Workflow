---
name: compare-design
description: Membandingkan screenshot aplikasi yang berjalan dengan prototipe dan mockup, menggolongkan tiap selisih, dan menentukan pihak mana yang menyimpang (aplikasi, prototipe, atau mockup). Bidang evaluasi; dipakai /audit-issue. Use when asked whether the live app matches the design; kata kunci - bandingkan aplikasi dengan desain, aplikasi beda dengan prototipe.
---
**Bidang:** evaluasi · **Peran (tim):** Auditor · **Dipakai di:** `/audit-issue` langkah 4

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Sinkron mockup dan prototipe). **Hanya-baca.**

## Masukan
Screenshot aplikasi dari `capture-live`; prototipe di situs terbit (alamat GitHub Pages dari memory project) atau di `origin/<utama>`; mockup di platform desain.

## Langkah
1. **Tiga sumber, nama yang sama** (`<layar>--<state>.png`) di `${TMPDIR:-/tmp}/uiux/audit/<slug>/`:
   | Folder | Isi | Cara |
   |---|---|---|
   | `app/` | aplikasi | `capture-live` |
   | `prototipe/` | prototipe | `node tools/test-states.cjs <KODE> --datar --base <alamat Pages>/ --out "<folder>/prototipe"` (dari checkout repo prototipe; tidak mengubah repo) |
   | `mockup/` | mockup | ekspor PNG 1x dari platform desain (kunci `design:<berkas>`, hanya membaca) |
2. **Ukur** pasangan yang ukurannya sama (web biasanya; native jarang persis sama):
   `node tools/compare-shots.cjs --mockup "<folder>/prototipe" --prototipe "<folder>/app" --out "<folder>/selisih-app"`
   Ukuran berbeda (kerapatan layar, bilah sistem) → bandingkan dengan mata per elemen, dan tulis bahwa pengukuran piksel tidak dipakai.
3. **Golongkan** tiap selisih dengan tabel toleransi di `design.md`: struktur / teks / token / render huruf / lainnya. Komponen native yang wajar berbeda dari prototipe (frame bukan tiruan native) **bukan** selisih: catat sebagai "perbedaan platform".
4. **Tentukan arah** tiap selisih, dengan bukti:
   | Arah | Tanda |
   |---|---|
   | Aplikasi menyimpang | prototipe = mockup, aplikasi berbeda |
   | Prototipe tertinggal | aplikasi = mockup, prototipe berbeda; atau ada tiket yang mengubah aplikasi setelah prototipe |
   | Mockup tertinggal | aplikasi = prototipe, mockup berbeda |
   | Belum pernah didesain | tidak ada prototipe maupun mockup untuk state itu |
   Riwayat (`git log -- prototypes/<KODE>`, tanggal PR) dipakai untuk memastikan urutan kejadian.
5. Tulis tabel `Layar/state | Aplikasi | Prototipe | Mockup | Beda? | Golongan | Arah | Keyakinan` di laporan audit.

## Keluaran
Bagian **Perbandingan aplikasi vs prototipe vs mockup** di laporan audit, dan saran tiket per arah (desain / Mobile / Frontend).

## Tidak boleh
Memperbaiki prototipe atau mockup saat audit. Menyimpulkan "aplikasi salah" tanpa memeriksa apakah prototipenya yang tertinggal.
