---
name: build-components
description: Menulis komponen HTML dan CSS untuk prototipe dari token, dengan memakai ulang komponen bersama dan memenuhi aksesibilitas; komponen bersama baru hanya setelah disetujui. Dipakai /develop-tiket. Use when asked to build UI components for a prototype; kata kunci - buat komponen, komponen prototipe, components.css.
---
**Bidang:** mockup dan prototipe · **Alat:** tidak ada · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md` (→ Selalu berhenti dan tanya), `~/.agent-workflow/uiux/skills/_shared/design.md`, dan di repo prototipe `docs/design/kaidah/aksesibilitas.md`, `docs/design/kaidah/sistem-desain.md`, `docs/komponen.html`.

## Langkah
1. Dari mockup, daftar komponen tiap layar. Untuk tiap komponen, urutan pilihan:
   | Urutan | Pilihan | Tempat |
   |---|---|---|
   | 1 | Komponen bersama apa adanya | `prototypes/shared/components.css` |
   | 2 | Komponen bersama + gaya tata letak khas layar | `<layar>.css` |
   | 3 | Komponen khas tiket | `<layar>.css`, awalan kelas nama layar (`.masuk__...`) |
   | 4 | Komponen bersama **baru** atau varian baru | **berhenti dan tanya**; setelah disetujui: `components.css` + contoh di `docs/komponen.html` |
2. **Hanya token**: tiap warna, jarak, ukuran huruf, radius, dan durasi lewat `var(--...)`. Nilai yang tidak ada di token → kembali ke `check-design-system`/tanya; bukan nilai mentah.
3. **Markup bermakna**: `button` untuk tindakan, `a` untuk pindah halaman, `label for` untuk kolom, judul berurutan, daftar sebagai `ul/ol`. Tidak ada `div` yang bisa diklik.
4. **Semua state komponen**: biasa, ditekan (`:active`), fokus (`:focus-visible`, sudah diatur `frame.css`), nonaktif, memuat (`aria-busy`), galat (`aria-invalid` + teks).
5. **Aksesibilitas saat menulis** (WCAG 2.2 AA): kontras teks 4,5:1; target tekan setinggi `--size-target-min`; nama terbaca untuk tiap elemen interaktif; urutan DOM = urutan baca; warna bukan satu-satunya penanda.
6. Komponen bersama yang diubah: periksa tiket lain yang memakainya (`git grep <kelas> -- prototypes`) dan jalankan `node tools/test-states.cjs` untuk **semua** tiket.

## Keluaran
Komponen siap dipakai `build-screens`; daftar komponen baru/berubah untuk halaman handover.

## Tidak boleh
Framework, pustaka CSS/JS, atau font dari luar. Meniru tampilan komponen native platform.
