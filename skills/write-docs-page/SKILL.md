---
name: write-docs-page
description: Menulis halaman handover tiket untuk developer dan menambahkan tiket ke beranda situs - tujuan, tautan tiap state, token yang dipakai, perilaku, dan catatan per platform. Bidang handoff; dipakai /develop-tiket. Use when asked to write a design handover page; kata kunci - halaman handover, dokumentasi tiket desain, handoff developer.
---
**Bidang:** handoff dan dokumentasi · **Peran (tim):** Release · **Dipakai di:** `/develop-tiket` langkah 9

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md`, `~/.agent-workflow/uiux/skills/_shared/report-format.md` (→ Halaman handover).

## Masukan
`rencana.md` (tujuan, AC, tabel layar dan state, tabel teks), `desain.md`, tabel gerak, daftar token/komponen baru, catatan tiruan server.

## Langkah
1. Dari akar worktree tiket: `python3 tools/handover.py <KODE>` → membuat `docs/tiket/<KODE>.html` (atau memperbarui tabel state-nya dari `tiket.json`) dan memperbarui beranda.
2. Tulis tiap bagian bertanda `ISI`, untuk pembaca **developer yang belum ikut diskusi desain**:
   | Bagian | Isi |
   |---|---|
   | Tujuan | masalah pengguna + AC, satu paragraf |
   | Layar dan state → "Kapan muncul" | syarat tiap state dalam bahasa perilaku ("server menolak email atau kata sandi") |
   | Token yang dipakai | nama token (bukan nilai), dipakai untuk apa, **baru?** ya/tidak |
   | Perilaku | perpindahan state dan layar, validasi, aturan tiruan server, teks, gerak (token durasi) |
   | Catatan per platform | padanan di Material/HIG/web dengan tautan pedoman; hal yang sengaja berbeda dari prototipe; padanan aksesibilitas native |
   | Dokumen kerja | tautan `validasi.md`, `rencana.md`, `desain.md`; `konsep.md` dan `riset.md` bila ada |
3. Halaman memakai `docs/docs.css` dan token saja (ikut diperiksa `lint-tokens`); semua tautan relatif.
4. Komponen bersama baru → pastikan contohnya ada di `docs/komponen.html`; pola lintas layar baru → usulkan tambahan `docs/pola.html` (berhenti dan tanya: itu dokumen bersama).
5. Periksa: tidak ada `ISI` tersisa (`grep -c ISI docs/tiket/<KODE>.html` = 0), `python3 tools/check-links.py`, `python3 tools/update-index.py --check`, `python3 tools/lint-tokens.py docs`.
6. Commit `docs: <KODE> halaman handover`, push.

## Keluaran
`docs/tiket/<KODE>.html` lengkap; beranda memuat tiket dengan tautan Handover.

## Tidak boleh
Menulis nilai mentah sebagai spesifikasi ("#1a5fd0", "16px"): developer mengambil nilai dari token. Menyebut prototipe sebagai kode yang bisa disalin ke produk.
