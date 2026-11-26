---
name: write-microcopy
description: Menulis teks antarmuka prototipe - label, pesan galat, keadaan kosong, teks bantuan - dengan suara dan nada produk, dan pesan galat yang menyebut apa yang terjadi, sebabnya, dan langkah berikutnya. Dipakai /develop-tiket. Use when asked to write UI copy or microcopy; kata kunci - microcopy, teks antarmuka, pesan error, UX writing.
---
**Bidang:** mockup dan prototipe · **Alat:** tidak ada · **Peran (tim):** Penulis UX · **Dipakai di:** `/develop-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/penulisan-ux.md` (termasuk bagian "Suara dan nada produk ini").

## Masukan
Layar dan state yang sudah ada markup-nya, tabel layar dan state di `rencana.md`, penamaan dari `structure-ia`, teks di aplikasi yang sudah ada.

## Langkah
1. Kumpulkan semua teks tiap layar × state ke satu tabel:
   | Layar?state | Elemen | Teks | Catatan |
   |---|---|---|---|
2. Tulis teks dengan daftar cek di `penulisan-ux.md`:
   - Tombol = kata kerja yang menyebut hasil. Satu istilah untuk satu hal (cocokkan dengan teks aplikasi yang ada).
   - **Pesan galat tiga bagian**: apa yang terjadi, sebabnya (bila berguna), langkah berikutnya. Tidak menyalahkan pengguna, tanpa kode teknis.
   - **Keadaan kosong**: apa yang belum ada + langkah pertama.
   - **Memuat**: teks status yang terbaca pembaca layar.
   - Tombol nonaktif: alasan yang terlihat di dekatnya.
3. Sapaan (kamu/Anda) dan nada mengikuti bagian "Suara dan nada produk ini". Belum diisi tim → tanya user sekali, lalu usulkan isinya untuk berkas itu (lewat PR tiket).
4. Periksa panjang: muat di frame terkecil, dan masih muat bila 30% lebih panjang.
5. Tulis teks ke `<layar>.html` (bukan ke JS), dan minta Desainer visual menyamakan mockup: **teks mockup dan prototipe harus sama huruf demi huruf**.
6. Teks alternatif gambar bermakna; gambar hiasan `alt=""` / `aria-hidden`.

## Keluaran
Teks final di prototipe + tabel teks di `rencana.md` (dipakai halaman handover dan developer).

## Tidak boleh
Mengubah alur, tata letak, atau AC lewat teks. Istilah internal tim atau singkatan yang tidak dikenal pengguna. Data atau nama orang sungguhan sebagai contoh.
