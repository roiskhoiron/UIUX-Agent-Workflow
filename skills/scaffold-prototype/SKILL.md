---
name: scaffold-prototype
description: Membuat folder prototipe sebuah tiket - tiket.json, halaman daftar state, kerangka tiap layar dengan frame platform target - memakai tools/scaffold.py di repo prototipe. Dipakai /develop-tiket. Use when asked to scaffold or start a prototype for a ticket; kata kunci - kerangka prototipe, scaffold prototipe, folder tiket.
---
**Bidang:** mockup dan prototipe · **Alat:** tidak ada · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 5

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Bentuk prototipe, Alat di repo prototipe).

## Masukan
Tabel layar dan state di `rencana.md`; platform target dan ukuran frame dari memory project.

## Langkah
1. Di akar worktree tiket (kunci `checkout:<path>` sudah dipegang):
   ```bash
   python3 tools/scaffold.py <KODE> --judul "<judul tiket>" --layar <id,id> --platform <android|ios|web> \
     [--lebar N --tinggi N] [--state kosong,memuat,berhasil,gagal,offline,<state khas>]
   ```
   `--lebar`/`--tinggi` hanya bila memory project menyebut ukuran selain bawaan. Tiket multi-platform: satu platform utama di `tiket.json`; perbedaan platform lain ditulis di halaman handover.
2. Layar dengan daftar state berbeda-beda → setelah scaffold, sunting `prototypes/<KODE>/tiket.json` per layar **dan** `states` di `<layar>.js` sampai sama. Tambah layar belakangan: `python3 tools/scaffold.py <KODE> --tambah-layar <id>`.
3. Isi `data/contoh.js` dari API contract tiket (Acuan): bentuk dan nama field mengikuti contract, **nilai selalu rekaan**; sebut sumber contract di komentar atas. Tidak ada contract → data rekaan seperlunya, dicatat "tanpa contract".
4. Periksa kerangka: `python3 tools/update-index.py --check`, `python3 tools/check-links.py`, `node tools/test-states.cjs <KODE>` (kerangka kosong pun harus lulus).
5. Commit `design: <KODE> kerangka prototipe`, push.

## Keluaran
`prototypes/<KODE>/` dengan `tiket.json`, `index.html`, `<layar>.html|css|js`, `data/contoh.js`; kerangka halaman handover `docs/tiket/<KODE>.html` (bagian `ISI` ditulis `write-docs-page`); beranda memuat tiket.

## Tidak boleh
Menimpa prototipe tiket lain. Menyunting daftar di antara penanda `daftar:mulai`/`daftar:selesai` dengan tangan (dibangkitkan `update-index.py`).
