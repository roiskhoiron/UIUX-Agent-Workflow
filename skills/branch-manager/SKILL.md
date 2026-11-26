---
name: branch-manager
description: Rilis sistem desain per versi di repo prototipe - lacak tiket yang sudah merged sejak tag terakhir, bandingkan token dan komponen bersama (baru/berubah/dihapus), pastikan hasil bangun tiap platform cocok, tulis catatan rilis lewat PR, periksa situs dokumentasi, dan tag setelah PR di-merge manusia. Dipanggil lewat `/branch-manager --rilis KODE-TIKET`. Use when asked to release design tokens, publish a design system version, or write design release notes; kata kunci - rilis token, rilis sistem desain, catatan rilis desain, tag versi desain.
argument-hint: --rilis KODE-TIKET
---
Siapkan rilis satu versi token dan komponen (`$ARGUMENTS`; `KODE-TIKET` = tiket tempat catatan rilis dikomentari). Sesi ini = **Release**: ikuti `~/.agent-workflow/uiux/agents/release.md`. Agen mengerjakan semua langkah dulu, lalu bertanya ke user: **Konfirmasi / Tolak / Ikuti rekomendasi agen**. Tindak lanjut feedback per tiket bukan di sini: itu `/rilis-tiket`. Argumen selain `--rilis KODE` → belum ada, berhenti dan tanya.

Baca dulu (jangan disalin ke sini): `~/.agent-workflow/uiux/skills/_shared/rules.md`, `design.md`, `report-format.md` (→ Catatan rilis). Skill khas: `~/.agent-workflow/uiux/skills/{build-tokens,publish-docs}/SKILL.md`.

Developer Mobile dan Frontend mengambil `build/android`, `build/ios`, dan `build/css` dari repo prototipe. Tag versi memberi mereka titik yang pasti, dan catatan rilis memberi tahu apa yang berubah.

```mermaid
flowchart LR
  F[fetch + tag terakhir] --> T[Tiket merged sejak tag] --> D[Selisih token dan komponen]
  D --> B[Hasil bangun cocok?] --> N[Catatan rilis + PR] --> Q{User}
  Q -- Tolak --> S[Berhenti]
  Q -- Konfirmasi --> W[Manusia merge PR] --> P[Situs terbit?] --> G[Tag vX.Y.Z] --> K[Komentar tiket]
```

## Langkah
0. **Prasyarat (sekali):** checklist **Platform tiket** lulus; `gh`/`glab` login; repo prototipe dan branch utama dari memory project.
1. **Fetch + titik awal:** `git -C <checkout> fetch origin --tags`. Tag terakhir: `git describe --tags --abbrev=0 --match 'v[0-9]*' origin/<utama>` (belum ada tag → seluruh riwayat; sebut di catatan). Catat **`<sha-rilis>`** = `git rev-parse origin/<utama>`.
2. **Lacak tiket:** `git log --first-parent --format='%h %s' <tag>..<sha-rilis>`; KODE dari judul commit/PR (`gh pr list --state merged --search ...`). Commit tanpa KODE → **tak terlacak**, ditandai. Baca status tiap tiket (adapter platform).
3. **Selisih token dan komponen** antara `<tag>` dan `<sha-rilis>`:
   - `git diff <tag> <sha-rilis> -- tokens/` → tabel token **baru / berubah / dihapus**, nilai sebelum dan sesudah, tiket asalnya. **Dihapus atau berganti nama = perubahan yang memutus**: sebut penggantinya.
   - `git diff --stat <tag> <sha-rilis> -- prototypes/shared/` → komponen yang berubah + tiketnya.
4. **Versi `vX.Y.Z`:** ada perubahan yang memutus → naik X; token/komponen baru → naik Y; hanya perbaikan nilai atau dokumen → naik Z. Tag sudah ada (`git ls-remote --tags origin vX.Y.Z`) atau ragu → tanya. Tag tidak pernah ditimpa.
5. **`build-tokens` (mode periksa):** di worktree sementara `git -C <checkout> worktree add --detach ../<repo>-rilis-vX.Y.Z <sha-rilis>`: `npm ci && npm run tokens:check` dan `npm run lint`. Tidak cocok → masuk rekomendasi (rilis ditunda sampai diperbaiki lewat PR); jangan memperbaiki di branch utama.
6. **Catatan rilis** `docs/rilis/vX.Y.Z.md` sesuai `report-format.md`, di branch `docs/<KODE-TIKET>` dari `<sha-rilis>` (worktree tiket biasa), PR ke `<utama>` berjudul `Rilis vX.Y.Z`. Hapus worktree rilis sementara (`git worktree remove ../<repo>-rilis-vX.Y.Z`, tanpa `--force`).
7. **Komentar di `KODE-TIKET`:** baris pertama tautan catatan rilis (PR), lalu versi, jumlah perubahan, perubahan yang memutus, rekomendasi. Tiket tidak ditransisikan.

**Tanya user** (ringkasan + rekomendasi + tautan PR): **Konfirmasi / Tolak / Ikuti rekomendasi agen**.
- **Tolak** → berhenti; PR tetap Draft atau ditutup sesuai jawaban.
- **Ikuti rekomendasi agen** → jalankan yang bisa dikerjakan agen (mis. PR perbaikan hasil bangun); yang butuh manusia → tunggu, lalu ulang dari langkah 1.
- **Konfirmasi** → langkah 8.

8. **Tunggu merge oleh manusia:** `gh pr view <N> --json state,mergeCommit` / `glab mr view <N>`. Belum merged → ingatkan user, berhenti (jalankan lagi nanti). Merged → `git fetch origin`; ada commit lain yang ikut masuk ke `<utama>` selain PR catatan rilis → lapor dan ulang dari langkah 1 sebelum tag.
9. **`publish-docs`:** situs GitHub Pages memuat `docs/rilis/`, `docs/tokens.html` terbaru, dan tiap tiket rilis ini terbuka di alamat tetapnya.
10. **Tag** beranotasi di commit hasil merge: `git tag -a vX.Y.Z <merge commit> -m "Rilis vX.Y.Z"`, lalu `git push origin vX.Y.Z` (tertulis eksplisit; guard hanya mengizinkan tag versi).
11. **Perbarui komentar** di `KODE-TIKET`: tag, alamat `docs/tokens.html`, dan baris "untuk developer: ambil ulang `build/`".

Ringkasan ke user:
| Versi | Tiket | Token baru/berubah/dihapus | Memutus? | Hasil bangun | PR catatan rilis | Situs | Tag |
|---|---|---|---|---|---|---|---|

**Larangan:** agen tidak pernah merge PR, push ke branch utama atau `gh-pages`, menimpa atau menghapus tag, atau memindah tiket ke Done.

## Berhenti lebih awal / galat
- `<utama>` maju dari `<sha-rilis>` sebelum tag → ulang dari langkah 1 (jangan men-tag commit yang belum dilacak).
- Berhenti di tengah → hapus worktree rilis sementara bila bersih, lalu lapor posisi terakhir.
- Tidak ada tag tanpa PR catatan rilis yang sudah di-merge manusia.
