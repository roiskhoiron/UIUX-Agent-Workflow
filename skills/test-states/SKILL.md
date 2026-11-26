---
name: test-states
description: Membuka tiap alamat state prototipe dengan Playwright, mengambil screenshot frame, dan memastikan tidak ada error konsol, berkas gagal dimuat, atau state yang tidak terpasang. Bidang evaluasi; dipakai /develop-tiket. Use when asked to test prototype states or capture state screenshots; kata kunci - uji state, screenshot tiap state, Playwright prototipe.
---
**Bidang:** evaluasi · **Peran (tim):** QA · **Dipakai di:** `/develop-tiket` langkah 7; juga `deploy-preview`, `publish-docs`, `revise-prototype`

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Alat di repo prototipe).

## Langkah
1. Dari akar worktree tiket (`npm install` dan `npx playwright install chromium` sekali bila belum):
   ```bash
   node tools/test-states.cjs <KODE> --datar --out docs/tickets/<KODE>/img
   ```
   Alat membuka server sendiri di port acak (tidak butuh kunci port), mematikan gerak dan tunda tiruan, lalu untuk tiap layar × state di `tiket.json` memeriksa:
   | Pemeriksaan | Gagal bila |
   |---|---|
   | State terpasang | `data-state` di halaman ≠ state yang diminta, atau state tidak dikenal `Proto.layar` |
   | Tanpa error | ada error konsol, error skrip, berkas gagal dimuat, atau HTTP ≥ 400 |
   | Frame | `.frame` tidak ada, atau ukurannya ≠ `tiket.json` |
   | Isi | frame tidak menampilkan teks apa pun di state itu |
   | Daftar state sama | ada state di `<layar>.js` yang tidak ada di `tiket.json` |
2. Hasil: `docs/tickets/<KODE>/img/<layar>--<state>.png` (di-commit) dan `laporan-uji/states/<KODE>.json` (tidak di-commit).
3. **Lihat tiap screenshot**: lulus mesin belum berarti benar. Periksa: state menampilkan case yang dimaksud, tidak ada teks terpotong atau tumpang tindih, isi tidak keluar frame.
4. Gagal → catat lokasi `<layar>?state=<state>` + pesan alat, kembalikan ke Prototyper; ini temuan **wajib**.
5. Situs yang sudah terbit (pratinjau atau Pages): tambah `--base <alamat>/` dan `--out "${TMPDIR:-/tmp}/uiux/<KODE>/terbit"`.
6. Tulis baris ringkasan (`n/n state lulus`) dan tabel layar × state × screenshot di `desain.md`. Commit `docs: <KODE> screenshot tiap state`.

## Keluaran
Screenshot tiap state di `docs/tickets/<KODE>/img/` (dipakai `sync-mockup`, Reviewer, dan halaman handover) + hasil lulus/gagal per state.

## Tidak boleh
Menghapus state dari `tiket.json` supaya uji lulus. Menaruh screenshot yang memuat data asli.
