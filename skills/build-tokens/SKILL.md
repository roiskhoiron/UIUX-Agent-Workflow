---
name: build-tokens
description: Membangun token DTCG di tokens/ menjadi CSS untuk prototipe dan berkas tiap platform (Android, iOS) dengan Style Dictionary; juga menambah atau mengubah token setelah disetujui. Dipakai /develop-tiket, /rilis-tiket, /branch-manager. Use when asked to build, add, or change design tokens; kata kunci - bangun token, Style Dictionary, tambah token, tokens.css.
---
**Bidang:** mockup dan prototipe · **Alat:** Style Dictionary · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 5; mode periksa di `/rilis-tiket` 3a dan `/branch-manager` langkah 5

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md` (→ Selalu berhenti dan tanya), `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Token dan Style Dictionary), dan di repo prototipe `docs/design/kaidah/sistem-desain.md`.

## Mode periksa (tidak mengubah apa pun)
`npm ci && npm run tokens:check`: membangun ulang lalu `git diff --exit-code` atas `build/`, `prototypes/shared/tokens.css`, `docs/tokens.html`. Tidak cocok → lapor; perbaikan lewat PR.

## Mode ubah
1. **Izin dulu.** Menambah atau mengubah token = berhenti dan tanya. Lanjut hanya bila user/Lead UI/UX sudah menyetujui token itu (dicatat di `rencana.md`: token, nilai, siapa, kapan).
2. Sunting `tokens/*.json` di worktree tiket:
   - Format DTCG: `$value`, `$type` (boleh diwarisi dari grup), `$description` untuk token semantik. Satuan px.
   - Warna baru: tambah di `color.base.*`, lalu token semantik yang menunjuknya lewat alias `{color.base...}`. CSS prototipe memakai yang semantik.
   - Nama: huruf kecil, tanda hubung; menyebut peran, bukan rupa (`color.feedback.warning`, bukan `color.kuning`).
   - **Mengganti nama atau menghapus** token = perubahan yang memutus bagi Android/iOS/web: tanya terpisah, dan sebut di PR.
3. `npm install` (bila `node_modules` belum ada) lalu `npm run tokens` → `build/css`, `build/android`, `build/ios`, `prototypes/shared/tokens.css`, `docs/tokens.html`.
4. Periksa hasilnya: token baru muncul di ketiga platform; kontras pasangan warna teks/latar baru memenuhi WCAG 1.4.3 (`check-a11y-live` nanti memeriksa di halaman).
5. Commit **sumber dan hasil bangun bersama**: `tokens: <KODE> tambah color.feedback.warning`.
6. Platform desain: sinkronkan variabel dari `tokens/` (Desainer visual, dengan kunci sesi).

## Keluaran
Token terbangun dan ter-commit; daftar token baru/berubah untuk halaman handover dan PR.

## Tidak boleh
Menyunting `build/`, `prototypes/shared/tokens.css`, atau `docs/tokens.html` dengan tangan. Mencampur format token lain. Menambah token "sementara" tanpa izin.
