---
name: wire-interactions
description: Menulis interaksi dan perpindahan layar prototipe dengan vanilla JS - event mengubah state lewat Proto.ubah atau Proto.ke, tidak mengubah halaman langsung. Dipakai /develop-tiket. Use when asked to add interactions or navigation to a prototype; kata kunci - interaksi prototipe, perpindahan layar, event handler.
---
**Bidang:** mockup dan prototipe · **Alat:** vanilla JS · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Lima aturan bentuk), alur pengguna di `rencana.md`.

## Langkah
1. Dari diagram alur, daftar tiap panah berlabel tindakan pengguna → itu interaksi yang harus hidup.
2. Pasang pendengar event di `<layar>.js` (delegasi di `document`, elemen ditandai `data-aksi="<nama>"`). Tiap pendengar hanya melakukan salah satu:
   | Tindakan | Cara |
   |---|---|
   | Mengubah isi state (mengetik, memilih) | `Proto.ubah({ kunci: nilai })` |
   | Pindah case | `Proto.ke('memuat', { ...isian yang dibawa })` |
   | Pindah layar | tautan biasa `<a href="lain.html?state=...">` |
   Pendengar **tidak** menyentuh DOM; `render` yang menampilkan akibatnya.
3. **Tiruan server**: `Proto.tunda(ms, fn)` lalu `Proto.ke('berhasil' | 'gagal' | 'offline')`. Aturan tiruannya (isian mana yang dianggap berhasil) ditulis di komentar dan di halaman handover. Tidak ada `fetch` ke server mana pun.
4. **Keyboard**: semua interaksi bisa dijalankan dengan Tab, Enter, dan Spasi; form dikirim lewat event `submit`, bukan klik tombol. Setelah pindah case, fokus dipindah ke isi baru bila perlu (judul hasil atau pesan galat).
5. Isian pengguna dipertahankan saat gagal (heuristik Nielsen 9). Tindakan tidak bisa dibatalkan → minta konfirmasi (heuristik 5).
6. Uji tangan tiap jalur di diagram dari state awal, lalu `node tools/test-states.cjs <KODE>` (alamat langsung tiap state tetap harus benar setelah interaksi ditambahkan).
7. Commit `design: <KODE> interaksi layar <id>`, push.

## Keluaran
Alur bisa dicoba dari awal sampai akhir dari `prototypes/<KODE>/`.

## Tidak boleh
Pustaka JS, modul ES, `localStorage` untuk keadaan alur, atau permintaan jaringan. `setTimeout` langsung untuk tunda tiruan (pakai `Proto.tunda`).
