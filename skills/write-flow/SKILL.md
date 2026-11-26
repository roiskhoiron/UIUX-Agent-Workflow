---
name: write-flow
description: Menulis alur pengguna sebuah tiket desain sebagai diagram di dokumen rencana, dengan tiap simpul dipetakan ke layar dan state prototipe. Bidang strategi; dipakai /develop-tiket. Use when asked to write a user flow diagram; kata kunci - alur pengguna, user flow, diagram alur.
---
**Bidang:** strategi dan struktur · **Peran (tim):** Information Architect · **Dipakai di:** `/develop-tiket` langkah 2 (tiket sedang dan besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Bentuk prototipe).

## Langkah
1. Tulis alur sebagai diagram **mermaid** `flowchart` di `rencana.md`. Aturan simpul:
   | Bentuk | Arti | Penamaan |
   |---|---|---|
   | Kotak | layar pada satu state | `<layar>:<state>`, mis. `masuk:kosong` |
   | Belah ketupat | keputusan sistem atau pengguna | pertanyaan singkat |
   | Bulat | awal dan akhir alur | kata benda |
   Panah diberi label tindakan pengguna ("tekan Masuk") atau jawaban sistem ("ditolak").
2. Alur memuat **jalur bahagia dan jalur gagal**: untuk tiap permintaan ke server ada cabang `memuat`, `berhasil`, `gagal`, `offline`; untuk tiap daftar ada `kosong`.
3. Turunkan **tabel layar dan state** dari diagram, tepat sama namanya:
   | Layar (id) | State | Kapan muncul | Data contoh | Mockup |
   |---|---|---|---|---|
   Nama layar dan state: huruf kecil, angka, tanda hubung (dipakai sebagai nama berkas dan `?state=`).
4. Periksa: tiap AC punya jalur di diagram; tiap simpul bisa dicapai; tiap jalur gagal punya jalan pulang (heuristik Nielsen 3 dan 9).
5. Alur yang belum bisa diputuskan (menunggu arah konsep) ditandai, bukan ditebak.

## Keluaran
Bagian **Alur pengguna** dan **Daftar layar dan state** di `rencana.md`. Tabel itu menjadi masukan `scaffold-prototype` (`--layar`, `--state`) dan `build-mockup`.

## Tidak boleh
Menamai state berbeda di diagram, `tiket.json`, dan mockup: satu nama dipakai di semua tempat.
