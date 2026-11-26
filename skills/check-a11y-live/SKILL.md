---
name: check-a11y-live
description: Memeriksa aksesibilitas pada halaman yang berjalan (prototipe tiap state, atau aplikasi web) - kontras, urutan fokus, nama elemen, ukuran target - terhadap WCAG 2.2 AA, dengan tools/a11y-check.cjs dan pemeriksaan tangan. Bidang evaluasi; dipakai /develop-tiket dan /audit-issue. Use when asked to check accessibility of a prototype or live page; kata kunci - cek aksesibilitas, a11y, WCAG, kontras, urutan fokus.
---
**Bidang:** evaluasi · **Peran (tim):** QA / Auditor · **Dipakai di:** `/develop-tiket` langkah 7, `/audit-issue` langkah 5

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/aksesibilitas.md` (butir, dan mana yang diperiksa alat).

## Langkah
1. **Saringan mesin**, dari akar worktree tiket:
   ```bash
   node tools/a11y-check.cjs <KODE>                      # tiap state prototipe
   node tools/a11y-check.cjs --url <alamat>              # satu halaman web yang berjalan (audit)
   ```
   Memeriksa: kontras teks (1.4.3), nama elemen interaktif (4.1.2), label kolom (3.3.2), alt gambar (1.1.1), ukuran target (2.5.8), urutan fokus dengan menekan Tab (2.4.3), `lang` (3.1.1), judul (2.4.2). Bila paket `@axe-core/playwright` terpasang di repo, hasil axe ikut digabung.
2. **Pemeriksaan tangan** untuk yang tidak bisa dilihat alat, per layar:
   | Butir | Cara |
   |---|---|
   | 1.3.1 struktur | judul berurutan, daftar dan tabel memakai elemen yang benar |
   | 1.4.1 warna | galat/berhasil/terpilih tetap terbaca tanpa warna |
   | 1.4.11 kontras non-teks | batas kolom dan penanda fokus 3:1 terhadap latar |
   | 2.1.1 keyboard | tiap interaksi jalan dengan Tab, Enter, Spasi; tidak ada jebakan fokus |
   | 2.4.7 fokus terlihat | penanda fokus tampak di tiap elemen |
   | 3.3.1 galat | pesan galat berupa teks dan terhubung ke kolomnya |
   | Status | perubahan state diumumkan (`role="status"` / `role="alert"`) |
3. Tiap temuan: `<layar>?state=<state>` · WCAG <butir> · elemen · apa yang salah · saran. Butir tingkat A dan AA = temuan **wajib**.
4. **Batas pemeriksaan ditulis jelas** di `desain.md`: pembaca layar (TalkBack, VoiceOver) tidak diuji agen; prototipe HTML tidak membuktikan aksesibilitas aplikasi native. Padanan native ditulis di catatan per platform halaman handover.
5. Audit aplikasi native (bukan web): periksa dari screenshot yang bisa dinilai (kontras, ukuran target, teks pengganti yang terlihat) dan sebut sisanya "tidak bisa diperiksa".

## Keluaran
Bagian **Aksesibilitas** di `desain.md` (atau laporan audit): hasil mesin, hasil tangan, batas.

## Tidak boleh
Menulis "lulus WCAG" atau "aksesibel" berdasar saringan mesin saja. Menurunkan temuan AA menjadi saran.
