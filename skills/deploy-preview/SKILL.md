---
name: deploy-preview
description: Memastikan pratinjau PR sebuah tiket terbit di preview/<KODE>/ lewat workflow GitHub Actions, lalu memeriksa bahwa tiap alamat state terbuka. Bidang handoff; dipakai /develop-tiket. Use when asked to deploy or verify a prototype preview; kata kunci - pratinjau prototipe, preview PR, GitHub Pages preview.
---
**Bidang:** handoff dan dokumentasi · **Peran (tim):** Release · **Dipakai di:** `/develop-tiket` langkah 9

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md` (→ Selalu berhenti dan tanya butir 2), `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Repo prototipe dan GitHub Pages).

Yang menerbitkan adalah workflow **Terbit** di repo prototipe, bukan agen. Skill ini memastikan dan memeriksa.

## Langkah
1. **Sebelum PR ada:** situs publik (memory project) dan tiket memuat desain yang belum dirilis → **berhenti dan tanya**; pratinjau terbit begitu PR dibuka.
2. Periksa sebelum push terakhir: `python3 tools/check-links.py` (tautan berawalan `/` rusak di `preview/<KODE>/`), `python3 tools/update-index.py --check`, tidak ada data asli di `prototypes/<KODE>/data/`.
3. Push branch tiket; pastikan nama branch berakhir dengan KODE (`design/UX-12` → `preview/UX-12/`).
4. Tunggu workflow: `gh run list --workflow Terbit --branch <branch> --limit 1` lalu `gh run watch <id>` (GitLab: `glab ci status`). Gagal → baca log (`gh run view <id> --log-failed`), perbaiki penyebab yang ada di branch tiket; penyebab di pengaturan repo/Pages → lapor ke user, **jangan** mengubah pengaturan.
5. Alamat pratinjau = `<alamat Pages>/preview/<KODE>/`. Periksa tiap state di situs terbit (Pages butuh sekitar satu menit setelah workflow selesai):
   ```bash
   node tools/test-states.cjs <KODE> --base "<alamat Pages>/preview/<KODE>/" --out "${TMPDIR:-/tmp}/uiux/<KODE>/terbit"
   ```
   404 untuk semua alamat → Pages belum dinyalakan atau masih menyiapkan: tunggu, ulangi sekali, lalu lapor.
6. Tulis ke PR dan (lewat `post-summary`) ke tiket: alamat prototipe penuh + tabel alamat tiap state:
   `python3 tools/states.py <KODE> --base "<alamat Pages>/preview/<KODE>/" --format md`
7. PR dari fork tidak diterbitkan workflow (token hanya-baca): sebut itu, dan beri cara lokal (`npx serve .`).

## Keluaran
Alamat pratinjau yang terbukti terbuka untuk tiap state, tertulis di PR.

## Tidak boleh
Push ke `gh-pages`, menjalankan penerbitan dengan tangan, atau mengubah pengaturan Pages (guard memblokirnya). Menulis alamat pratinjau di tiket sebelum diperiksa terbuka.
