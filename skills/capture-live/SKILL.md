---
name: capture-live
description: Mengambil screenshot aplikasi yang berjalan pada layar dan state yang dipersoalkan, seukuran frame platformnya, sebagai bahan pembanding dengan prototipe dan mockup. Bidang evaluasi; dipakai /audit-issue. Use when asked to capture the live app for a design audit; kata kunci - screenshot aplikasi, tangkap layar aplikasi berjalan.
---
**Bidang:** evaluasi · **Peran (tim):** Auditor · **Dipakai di:** `/audit-issue` langkah 3

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md`. Skill ini **hanya-baca**: tidak mengubah aplikasi, data, atau repo.

## Langkah
1. Tentukan yang ditangkap dari `split-questions`: layar × state, platform, versi aplikasi, ukuran layar (ukuran frame platform dari memory project, supaya sebanding dengan prototipe).
2. Pilih cara menurut platform, dari yang paling ringan:
   | Platform | Cara | Catatan |
   |---|---|---|
   | Web | `node tools/capture.cjs <URL> --out "${TMPDIR:-/tmp}/uiux/audit/<slug>/app/<layar>--<state>.png" --lebar <w> --tinggi <h>` (dari checkout repo prototipe; hanya membuka dan memotret) | halaman di balik login → pakai akun uji yang disediakan user; tidak ada → minta screenshot |
   | Android / iOS | alat perangkat yang tersedia di sesi (emulator/simulator dan alat tangkap layarnya), build yang **sudah ada** untuk versi itu | workflow ini tidak membangun aplikasi; tidak ada alat → minta screenshot dari user |
   | Apa pun | screenshot dari lampiran atau dari user | tandai sumbernya "dari pelapor" |
3. Mencapai state tertentu: `kosong` (akun uji tanpa data), `gagal`/`offline` (matikan jaringan perangkat uji), `memuat` (sering tidak tertangkap: catat). State yang tidak bisa dicapai tanpa menulis data → **tidak dipaksakan**; tulis "tidak ditangkap" + alasannya.
4. Nama berkas `<layar>--<state>.png`, sama dengan penamaan prototipe, di `${TMPDIR:-/tmp}/uiux/audit/<slug>/app/`.
5. Catat per gambar: versi/build, perangkat atau ukuran jendela, tanggal, sumber (ditangkap agen / dari pelapor).
6. Screenshot memuat data pengguna sungguhan → jangan disalin ke repo atau laporan publik; samarkan atau deskripsikan.

## Keluaran
Folder screenshot aplikasi + tabel keterangan, untuk `compare-design`.

## Tidak boleh
Login dengan akun nyata, mengisi atau mengirim form, mengubah data di produksi. Membangun atau memasang build baru.
