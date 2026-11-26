---
name: structure-ia
description: Menyusun arsitektur informasi dan navigasi untuk sebuah tiket desain, beserta rencana card sorting bila pengelompokannya belum jelas. Bidang strategi; dipakai /develop-tiket. Use when asked to design information architecture or navigation; kata kunci - arsitektur informasi, navigasi, card sorting, struktur menu.
---
**Bidang:** strategi dan struktur · **Peran (tim):** Information Architect · **Dipakai di:** `/develop-tiket` langkah 2 (tiket besar; sedang bila navigasi berubah)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/hukum-ux.md` (Hick, Jakob, Gestalt) serta `docs/design/kaidah/platform.md`.

## Langkah
1. **Inventaris isi**: daftar informasi dan tindakan yang harus ada (dari AC dan perjalanan pengguna). Tandai mana yang sudah ada di aplikasi.
2. **Kelompokkan** menurut cara pengguna menyebutnya (kata dari riset), bukan menurut struktur data atau tim.
3. **Struktur** sebagai pohon (daftar berindentasi atau mermaid): tiap simpul = layar atau bagian layar; kedalaman dan jumlah pilihan per tingkat disebut.
4. **Navigasi**: pola yang dipakai (bilah bawah, tab, daftar-rincian, laci) mengikuti pedoman platform target dan pola yang sudah dipakai aplikasi. Menyimpang → sebut kaidah yang dilanggar dan imbalannya (`kaidah.md`).
5. **Penamaan**: label menu dan judul layar; satu istilah untuk satu hal. Diteruskan ke `write-microcopy`.
6. Pengelompokan atau penamaan masih diperdebatkan → tulis **rencana card sorting** untuk dijalankan manusia: daftar kartu (15–30), jenis (terbuka/tertutup), peserta. Agen tidak mensimulasikan hasilnya.
7. Periksa terhadap struktur yang ada: apa yang pindah, apa yang hilang, tautan lama mana yang putus.

## Keluaran
Bagian **Struktur dan navigasi** di `rencana.md`; rencana card sorting (bila ada) di `docs/tickets/<KODE>/card-sorting.md`.

## Tidak boleh
Mengubah navigasi global aplikasi di tiket yang tidak memintanya: usulkan sebagai tiket terpisah.
