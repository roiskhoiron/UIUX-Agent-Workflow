---
name: benchmark-patterns
description: Membandingkan pola antarmuka di produk sejenis dan di pedoman platform (Material Design, Human Interface Guidelines, pola web) untuk sebuah tiket desain. Bidang riset; dipakai /validate-tiket untuk tiket sedang dan besar. Use when asked to benchmark UI patterns or compare competitors; kata kunci - benchmark pola, pola produk sejenis, pedoman platform.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/validate-tiket` langkah 5 (tiket sedang dan besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/platform.md`.

## Langkah
1. Tentukan pola yang dibandingkan dari tiket (mis. "pemilihan tanggal", "keadaan kosong daftar"). Paling banyak tiga pola per tiket.
2. **Pedoman platform dulu**: buka halaman komponen/pola yang sepadan di pedoman platform target (memory project → Platform target) dan tautkan. Angka (ukuran, jarak) diambil dari halaman itu, bukan dari ingatan.
3. **Sistem desain sendiri**: apakah pola ini sudah ada di `docs/pola.html` atau `docs/komponen.html`? Sudah → itu pilihan bawaan (hukum Jakob: konsisten dengan yang dikenal).
4. **Produk sejenis** (2–4 produk yang dipakai pengguna sasaran): catat cara mereka menyelesaikan pola itu dari sumber yang bisa ditautkan atau screenshot yang diberikan user. Tidak bisa mengakses produknya → tulis "tidak diperiksa", jangan mendeskripsikan dari ingatan.
5. Tabel hasil:
   | Pola | Pedoman platform (tautan) | Sistem desain kita | Produk sejenis | Saran | Tingkat bukti |
   |---|---|---|---|---|---|
   Pedoman resmi = **Sedang**; pola produk lain = **Lemah**.

## Keluaran
Bagian **Pola pembanding** di `riset.md`; saran yang menuntut komponen baru diteruskan ke `check-design-system`.

## Tidak boleh
Menyalin tampilan produk lain. Yang dibandingkan adalah pola interaksi, bukan gaya visual atau aset.
