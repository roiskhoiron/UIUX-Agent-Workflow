---
name: sync-mockup
description: Membandingkan screenshot prototipe dengan mockup pada tiap state, menggolongkan tiap selisih menurut toleransi (struktur, teks, token harus sama; render huruf diabaikan; sisanya diputuskan Lead UI/UX), dan menyelesaikannya sebelum Ready To Review. Bidang evaluasi; dipakai /develop-tiket. Use when asked to compare a prototype against its mockup; kata kunci - sinkron mockup, bandingkan mockup dan prototipe, visual diff.
---
**Bidang:** evaluasi · **Peran (tim):** QA · **Dipakai di:** `/develop-tiket` langkah 7, `/rilis-tiket` 3c

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Sinkron mockup dan prototipe, tabel toleransi).

## Masukan
Screenshot prototipe dari `test-states` (`docs/tickets/<KODE>/img/<layar>--<state>.png`); mockup di platform desain.

## Langkah
1. **Kelengkapan dua arah**: tiap layar × state di `tiket.json` punya frame mockup bernama `<layar>--<state>`, dan sebaliknya. Yang tidak berpasangan = temuan wajib (buat padanannya, atau hapus dengan alasan tertulis).
2. **Ekspor mockup** (kunci `design:<berkas>`, hanya membaca): PNG **1x seukuran frame** ke `${TMPDIR:-/tmp}/uiux/<KODE>/mockup/`.
3. **Ukur**:
   ```bash
   node tools/compare-shots.cjs --mockup "${TMPDIR:-/tmp}/uiux/<KODE>/mockup" \
     --prototipe docs/tickets/<KODE>/img --out "${TMPDIR:-/tmp}/uiux/<KODE>/selisih"
   ```
   `ukuran-beda` → mockup diekspor dengan skala atau ukuran frame yang salah: perbaiki ekspor dulu.
4. **Golongkan tiap selisih** (buka gambar selisih + kedua sumber; alat hanya mengukur piksel):
   | Golongan | Cara memeriksa | Tindakan |
   |---|---|---|
   | Struktur | elemen, urutan, pengelompokan | **harus sama**: perbaiki prototipe atau mockup |
   | Teks | bandingkan huruf demi huruf (teks mockup dari platform desain vs `textContent`) | **harus sama** |
   | Token | nilai warna/jarak/huruf di mockup vs token yang dipakai CSS | **harus sama** |
   | Render huruf | tepi huruf, kerning, geser sub-piksel | diabaikan, dicatat |
   | Lainnya | bayangan, pembulatan, ikon | **menunggu Lead UI/UX**: agen tidak memutuskan |
5. Mana yang diperbaiki, prototipe atau mockup? Yang benar adalah yang sesuai `rencana.md` dan token; ragu → tanya SPV. Tiket kecil yang dikerjakan terbalik: mockup yang mengikuti prototipe.
6. Ulangi 2–4 setelah perbaikan sampai hanya tersisa golongan "render huruf" dan "menunggu Lead".
7. Tulis bagian **Selisih dengan mockup** di `desain.md`; salin gambar selisih yang menunggu keputusan ke `docs/tickets/<KODE>/img/selisih-<layar>--<state>.png`.

Tidak ada konektor platform desain → pembanding memakai gambar mockup dari user; pemeriksaan teks dan token dikerjakan dari gambar dan dicatat sebagai batas.

## Keluaran
Tabel selisih per state dengan golongan dan tindakan; daftar yang menunggu Lead UI/UX untuk PR dan komentar tiket.

## Tidak boleh
Menaikkan `--ambang` atau `--toleransi` supaya lulus. Menggolongkan selisih struktur, teks, atau token sebagai "render huruf".
