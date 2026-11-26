---
name: publish-docs
description: Setelah PR di-merge manusia, memeriksa bahwa GitHub Pages menerbitkan prototipe dan halaman handover di alamat tetapnya dan pratinjau sudah dihapus. Bidang handoff; dipakai /rilis-tiket dan /branch-manager. Use when asked to verify the design docs site is published; kata kunci - terbitkan dokumentasi, situs dokumentasi desain, alamat tetap prototipe.
---
**Bidang:** handoff dan dokumentasi · **Peran (tim):** Release · **Dipakai di:** `/rilis-tiket` langkah 3a, `/branch-manager` langkah 9

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Repo prototipe dan GitHub Pages).

Agen **tidak menerbitkan**: merge oleh manusia memicu workflow Terbit. Skill ini memeriksa hasilnya.

## Langkah
1. Pastikan PR tiket **merged** (`gh pr view <n> --json state,mergedAt,mergeCommit`). Belum → lapor "menunggu merge oleh manusia", selesai.
2. Workflow Terbit untuk commit merge selesai: `gh run list --workflow Terbit --branch <utama> --limit 3`. Gagal → baca log, lapor penyebabnya; perbaikan lewat PR baru, bukan push ke branch utama.
3. Periksa alamat tetap (dari checkout repo prototipe yang sudah `git fetch`; tidak mengubah repo):
   ```bash
   node tools/test-states.cjs <KODE> --base "<alamat Pages>/" --out "${TMPDIR:-/tmp}/uiux/<KODE>/tetap"
   ```
   | Alamat | Harus |
   |---|---|
   | `<alamat Pages>/prototypes/<KODE>/` dan tiap `?state=` | terbuka, state terpasang |
   | `<alamat Pages>/docs/tiket/<KODE>.html` | terbuka |
   | `<alamat Pages>/` (beranda) | memuat tiket |
   | `<alamat Pages>/docs/tokens.html` | memuat token baru tiket (bila ada) |
   | `<alamat Pages>/preview/<KODE>/` | **sudah hilang** (404) |
4. Pratinjau masih ada lebih dari beberapa menit setelah PR ditutup → lapor (workflow untuk event `closed` gagal); jangan menghapus dari `gh-pages` sendiri.
5. PR mengubah `tokens/` → `build/android` dan `build/ios` di branch utama memuat token itu (developer mengambil dari sana).
6. Komentar tiket (adapter platform): alamat tetap prototipe + halaman handover, ditujukan ke developer. Gaya di `report-format.md`.

## Keluaran
Tabel alamat → terbuka/tidak, dan komentar tiket berisi alamat tetap.

## Tidak boleh
Push ke branch utama atau `gh-pages`, mengubah pengaturan Pages, memindah tiket ke Done.
