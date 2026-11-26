---
name: size-design
description: Menentukan ukuran tiket desain (Kecil, Sedang, Besar) dan dengan itu skill mana yang dijalankan dan dilewati. Bidang strategi; langkah awal /validate-tiket. Use when asked to size a design ticket or decide how deep the design process should go; kata kunci - ukuran tiket desain, kedalaman proses desain.
---
**Bidang:** strategi dan struktur · **Peran (tim):** Information Architect (atau Validator) · **Dipakai di:** `/validate-tiket` langkah 4

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/skillset.md` (→ Kedalaman mengikuti ukuran tiket), dan di repo prototipe `docs/design/kaidah/proses.md`.

## Langkah
1. Jawab lima pertanyaan dari tiket, AC, dan repo prototipe (`tokens/`, `docs/komponen.html`, `prototypes/`):
   | Pertanyaan | Kecil | Sedang | Besar |
   |---|---|---|---|
   | Layar | layar yang sudah ada | 1–2 layar baru | banyak layar baru atau alur baru |
   | Pola | tidak berubah | pola yang sudah ada di sistem desain | pola baru |
   | Komponen dan token | tidak ada yang baru | tidak ada yang baru | komponen atau token baru |
   | Navigasi dan struktur | tidak berubah | tidak berubah | berubah |
   | Ketidakpastian tentang pengguna | rendah | rendah | tinggi (masalahnya sendiri belum jelas) |
2. Ukuran = kolom **paling kanan** yang kena salah satu jawaban. Contoh: ubah teks, perbaiki jarak atau warna = Kecil; layar baru dengan pola yang ada = Sedang; alur baru, komponen baru, atau perombakan tampilan = Besar.
3. Ragu di antara dua ukuran → pilih yang lebih kecil dan tulis **pemicu naik ukuran** (mis. "naik ke Besar bila ternyata butuh komponen baru").
4. Tulis daftar skill yang **jalan** dan yang **dilewati** menurut tabel di `skillset.md`.
5. User meminta kedalaman lain (mis. eksplorasi konsep untuk tiket sedang) → ikuti, dan catat bahwa itu permintaan.

## Keluaran
Bagian **Ukuran tiket** di laporan validasi: ukuran, alasan per pertanyaan, skill jalan/dilewati, pemicu naik ukuran.

## Tidak boleh
Menurunkan ukuran supaya riset bisa dilewati. Ukuran mengikuti isi tiket, bukan tenggat.
