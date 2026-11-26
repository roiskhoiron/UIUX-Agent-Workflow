---
name: map-journey
description: Memetakan perjalanan pengguna untuk sebuah tiket desain - langkah, tujuan tiap langkah, dan titik sulit - sebagai dasar alur dan daftar layar. Bidang strategi; dipakai /develop-tiket. Use when asked for a user journey map; kata kunci - perjalanan pengguna, journey map, titik sulit.
---
**Bidang:** strategi dan struktur · **Peran (tim):** Information Architect · **Dipakai di:** `/develop-tiket` langkah 2 (tiket besar; sedang bila navigasi berubah)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/hukum-ux.md` (aturan peak-end).

## Masukan
Rumusan masalah dan temuan di `riset.md`, AC tiket.

## Langkah
1. Tetapkan satu pengguna dan satu tujuan (dari `frame-problem`). Beberapa jenis pengguna → satu peta per jenis, paling banyak tiga.
2. Tulis perjalanan **dari sudut pengguna**, termasuk yang terjadi sebelum dan sesudah aplikasi dibuka:
   | # | Tahap | Yang dilakukan pengguna | Tujuannya di langkah ini | Titik sulit | Dasar (tingkat bukti) |
   |---|---|---|---|---|---|
3. Tiap titik sulit harus punya dasar: temuan riset (Kuat), data pemakaian, atau ditandai **Hipotesis**.
4. Tandai **puncak** (langkah paling menentukan atau paling menyulitkan) dan **akhir** perjalanan: dua titik ini mendapat perhatian desain lebih (aturan peak-end).
5. Turunkan **peluang desain**: tiap titik sulit → apa yang bisa diubah di tiket ini, dan apa yang di luar lingkup.

## Keluaran
Bagian **Perjalanan pengguna** di `rencana.md`. Dipakai `structure-ia` dan `write-flow`.

## Tidak boleh
Menulis emosi atau kutipan pengguna yang tidak ada di bahan riset.
