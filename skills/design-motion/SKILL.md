---
name: design-motion
description: Menetapkan transisi dan umpan balik gerak prototipe beserta durasinya dengan CSS dan token motion, menghormati pengaturan kurangi gerakan. Dipakai /develop-tiket. Use when asked to add motion, transitions, or micro-interactions to a prototype; kata kunci - gerak, transisi, animasi, micro-interaction, durasi.
---
**Bidang:** mockup dan prototipe · **Alat:** CSS · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md`, dan di repo prototipe `docs/pola.html` (→ Gerak), `docs/design/kaidah/aksesibilitas.md`.

## Langkah
1. Gerak hanya untuk tiga keperluan; tiap gerak menyebut keperluannya:
   | Keperluan | Contoh | Token durasi |
   |---|---|---|
   | Umpan balik sentuh | tombol ditekan, butir dipilih | `--motion-duration-fast` |
   | Pergantian state | memuat → berhasil, pesan muncul | `--motion-duration-base` |
   | Perpindahan layar atau bagian besar | panel masuk | `--motion-duration-slow` |
   Kurva: `--motion-easing-standard`. Durasi atau kurva di luar token → berhenti dan tanya (token baru).
2. Tulis dengan CSS `transition`/`animation` pada properti `opacity` dan `transform` saja (tidak menggeser tata letak). Tidak ada pustaka animasi, tidak ada animasi lewat JS.
3. Gerak **tidak boleh menahan** pengguna: tidak ada tindakan yang menunggu animasi selesai, tidak ada gerak berulang selain penanda memuat.
4. **Kurangi gerakan**: `frame.css` sudah mematikan durasi saat `prefers-reduced-motion: reduce`. Pastikan isi tetap tampil benar tanpa gerak (tidak ada elemen yang baru terlihat di akhir animasi).
5. Tidak ada kedipan lebih dari tiga kali per detik (WCAG 2.3.1).
6. Catat tiap gerak di tabel untuk halaman handover dan untuk QA:
   | Layar?state | Elemen | Pemicu | Properti | Durasi (token) | Padanan platform |
   |---|---|---|---|---|---|
   Padanan platform diisi seperlunya dari pedoman (mis. durasi Material), dengan tautan.
7. `node tools/test-states.cjs <KODE>` tetap lulus (uji berjalan dengan gerak dimatikan). Commit `design: <KODE> gerak`.

## Keluaran
Gerak di prototipe + tabel gerak untuk handover.

## Tidak boleh
Gerak hiasan tanpa keperluan. Nilai durasi mentah di CSS.
