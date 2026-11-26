---
name: inventory-screens
description: Mendaftar layar dan komponen yang terdampak sebuah tiket desain, beserta state yang dibutuhkan tiap layar. Bidang strategi; dipakai /validate-tiket. Use when asked to inventory affected screens or components; kata kunci - inventaris layar, layar terdampak, komponen terdampak.
---
**Bidang:** strategi dan struktur · **Peran (tim):** Information Architect · **Dipakai di:** `/validate-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Bentuk prototipe).

## Masukan
Tiket + AC, mockup/rujukan bila ada, repo prototipe di `origin/<utama>` (dibaca tanpa checkout: `git show origin/<utama>:<path>`, `git ls-tree`).

## Langkah
1. Dari AC, daftar tiap layar yang disebut atau tersirat.
2. Cocokkan dengan yang sudah ada: `prototypes/*/tiket.json` (layar dan state per tiket lama) dan `docs/komponen.html`.
   | Layar | Status | Tiket asal (bila ada) | State yang dibutuhkan | State yang belum ada |
   |---|---|---|---|---|
   Status: **baru** / **berubah** / **dipakai ulang tanpa perubahan**.
3. State minimal layar yang memuat data: `kosong`, `memuat`, `berhasil`, `gagal`, `offline`. Tambah state khas dari AC (mis. `terkunci`, `sebagian`). State baku yang memang tidak mungkin terjadi → tulis alasannya, jangan dihapus diam-diam.
4. Daftar komponen yang dipakai tiap layar → diteruskan ke `check-design-system`.
5. Layar yang **berubah** dan dimiliki tiket lain yang masih terbuka → tandai sebagai risiko bentrok (diteruskan ke `find-related`).
6. Hitung kasar: jumlah layar × state. Angka ini masuk laporan sebagai ukuran pekerjaan.

## Keluaran
Bagian **Layar dan komponen terdampak** di laporan validasi.

## Tidak boleh
Mengubah repo: skill ini hanya membaca.
