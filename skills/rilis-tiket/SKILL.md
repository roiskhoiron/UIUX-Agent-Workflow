---
name: rilis-tiket
description: Tindak lanjut feedback tiket desain UI/UX yang sudah Ready To Review atau Done - kembalikan ke Todo, revisi kecil prototipe, siapkan dan olah uji kegunaan, tetapkan metrik, dan setelah PR di-merge manusia pastikan token terbangun dan situs dokumentasi terbit. Dipanggil lewat `/rilis-tiket KODE...`. Use when asked to follow up design review feedback or confirm a design ticket is published; kata kunci - rilis tiket desain, feedback desain, revisi prototipe, terbitkan dokumentasi.
argument-hint: KODE...
---
Tindak lanjuti feedback untuk satu atau lebih tiket desain (`$ARGUMENTS`). Sesi ini = **Release**: ikuti `~/.agent-workflow/uiux/agents/release.md`. Keputusan (izin Todo, izin revisi) ke user lewat chat: ringkasan + satu saran. Rilis token dan komponen per versi bukan di sini: itu `/branch-manager --rilis`.

Baca dulu (jangan disalin ke sini): `~/.agent-workflow/uiux/skills/_shared/rules.md`, `design.md`, `kaidah.md`, `report-format.md`. Skill khas dibaca saat dipakai: `~/.agent-workflow/uiux/skills/<nama>/SKILL.md`.

```mermaid
flowchart LR
  T[Tiket + feedback terakhir] --> D{Keadaan}
  D -- PR sudah merged --> P[Token terbangun? Situs terbit?] --> K[Komentar: alamat tetap]
  D -- Ditolak --> R[Izin user] --> O[Todo + komentar arahan]
  D -- Revisi kecil --> V[Revisi prototipe + mockup] --> Q[Evaluasi ulang] --> C[Komentar]
  D -- Minta uji kegunaan --> U[Skenario uji] --> H[Manusia menguji] --> S[Olah hasil]
  D -- Tanpa feedback --> N[Lapor saja]
```

## Langkah
0. **Prasyarat (sekali):** checklist **Platform tiket** dan **Platform dokumentasi** lulus (`rules.md`); daftar status project punya **Todo**; repo prototipe dan branch utama dari memory project. `git -C <checkout> fetch origin`.
1. **`read-feedback`, per tiket:** baca tiket + komentar (status Ready To Review/Done; status lain → lapor dan lewati), PR-nya (`gh pr list --state all --search <KODE>` / `glab mr list --all --search <KODE>`) + komentar review. **Feedback terakhir** = komentar manusia terbaru (tiket + PR) setelah komentar agen terakhir. Persetujuan visual hanya sah dari Lead UI/UX (memory project) atau orang yang ia tunjuk.
2. **Pilih tindakan:**
   | Keadaan | Tindakan |
   |---|---|
   | PR sudah **merged** | 3a |
   | Ditolak (arah desain salah, kebutuhan berubah) | 3b |
   | Disetujui dengan revisi kecil (teks, jarak, warna, satu state) | 3c |
   | Diminta uji kegunaan sebelum disetujui | 3d |
   | Disetujui, belum merged | Lapor: menunggu merge oleh manusia. Agen tidak merge |
   | Tidak ada feedback | Lapor, tanpa tindakan |
   Beberapa keadaan sekaligus → urutan **merged > ditolak > revisi > uji**. Feedback saling bertentangan → tanya user, jangan menebak.
3. **Tindakan:**
   - **3a Sudah merged, pastikan terbit:**
     1. PR itu mengubah `tokens/` → **`build-tokens`** dalam mode periksa: `npm run tokens:check` di worktree sementara dari `origin/<utama>`; tidak cocok → lapor (CI seharusnya menolaknya) dan sarankan tiket perbaikan, jangan push ke branch utama.
     2. **`publish-docs`**: alamat tetap `prototypes/<KODE>/` dan `docs/tiket/<KODE>.html` terbuka di GitHub Pages, tiap state lulus, dan `preview/<KODE>/` sudah hilang.
     3. **`define-metrics`** (tiket sedang/besar, bila belum ada): ukuran keberhasilan desain dengan kerangka HEART, ditulis di `docs/tickets/<KODE>/metrik.md` lewat PR `docs/<KODE>`.
     4. Komentar tiket: alamat tetap prototipe + halaman handover, untuk developer.
   - **3b Ditolak:** ringkas arahan (apa yang ditolak, dari siapa, di mana). Minta izin user; "ya" → pindah status ke **Todo** + komentar ringkasan arahan (baris pertama tautan PR). Putaran berikutnya lewat `/validate-tiket` (validasi ulang) lalu `/develop-tiket`. Tidak dijawab ya → tidak ada perubahan.
   - **3c Revisi kecil:** **`revise-prototype`** di branch tiket yang sama (worktree tiket; sudah dihapus → buat ulang dari `origin/<branch>`), prototipe **dan** mockup. Lalu evaluasi ulang secukupnya: `lint-tokens`, `test-states`, `sync-mockup` untuk layar yang berubah; perbarui `desain.md` dan screenshot; push; komentar di PR dan tiket: apa yang diubah + alamat pratinjau. Revisi yang ternyata menyentuh token/komponen bersama, alur, atau lebih dari satu layar → bukan revisi kecil: perlakukan sebagai 3b.
   - **3d Uji kegunaan:** **`plan-usability-test`** (skenario tugas, kriteria berhasil, kuesioner SUS) → serahkan ke manusia, **berhenti**. Agen tidak mensimulasikan peserta. Setelah catatan/transkrip diberikan: **`synthesize-research`** → temuan bertingkat bukti di `riset.md`; temuan yang menuntut perubahan → usulkan 3b atau 3c ke user.
4. **Ringkasan** ke user:
   | KODE | Feedback | Tindakan | Alamat / PR | Status |
   |---|---|---|---|---|

Agen tidak pernah memindah tiket ke Done, tidak merge PR, dan tidak push ke branch utama atau `gh-pages`.

## Berhenti lebih awal / galat
- Platform tiket belum dipilih, adapter atau `gh`/`glab` tidak terjangkau, status Todo belum ada di daftar → berhenti dan tanya.
- Situs tidak terbit setelah merge (workflow Terbit gagal, Pages belum dinyalakan) → lapor penyebab yang terlihat (`gh run list --workflow Terbit`), jangan mengubah pengaturan Pages.
- Tidak ada yang dipindah ke Todo tanpa jawaban "ya".
