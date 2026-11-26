---
name: lint-tokens
description: Mencari nilai warna atau ukuran mentah di CSS prototipe yang tidak lewat token, dengan tools/lint-tokens.py. Bidang evaluasi; dipakai /develop-tiket. Use when asked to lint tokens or find hardcoded colors and sizes; kata kunci - lint token, nilai mentah, hardcode warna.
---
**Bidang:** evaluasi · **Peran (tim):** QA · **Dipakai di:** `/develop-tiket` langkah 7; juga CI repo prototipe (`periksa.yml`)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Token dan Style Dictionary).

## Langkah
1. Dari akar worktree tiket:
   ```bash
   python3 tools/lint-tokens.py prototypes/<KODE>     # tiket ini
   python3 tools/lint-tokens.py                       # prototypes/ dan docs/ (yang dijalankan CI)
   ```
   Yang diperiksa: berkas `.css` dan blok `<style>` di `.html`; yang dicari: warna hex, fungsi warna (`rgb()`, `hsl()`, …), nama warna, dan ukuran bersatuan (`px`, `rem`, `em`, `pt`, `ms`, `s`) di luar `var(--...)`. `0`, persen, dan nilai tanpa satuan lolos. `prototypes/shared/tokens.css` dilewati.
2. Tiap temuan → ganti dengan token yang maknanya cocok (bukan yang nilainya kebetulan sama):
   | Temuan | Perbaikan |
   |---|---|
   | `color: #c62828` | `color: var(--color-feedback-error)` |
   | `gap: 16px` | `gap: var(--space-4)` |
   | `transition: opacity 200ms` | `transition: opacity var(--motion-duration-base) var(--motion-easing-standard)` |
3. **Tidak ada token yang cocok** → jangan menulis nilai mentah dan jangan menambah token sendiri: catat sebagai kebutuhan token, **berhenti dan tanya** (`rules.md`).
4. Pengecualian per baris `/* lint-tokens: boleh */` hanya untuk nilai yang memang bukan token desain (mis. lebar maksimum halaman dokumentasi). Tiap pengecualian baru disebut di PR dengan alasannya; di CSS prototipe tiket hampir tidak pernah perlu.
5. Periksa juga yang tidak tertangkap alat: atribut `style` di HTML (hanya ukuran frame yang boleh), nilai di `<layar>.js`, dan baris lanjutan deklarasi multi-baris.
6. Temuan lint = **wajib**. Tulis hasilnya (`bersih` atau jumlah temuan + pengecualian) di `desain.md`.

## Keluaran
`lint-tokens: bersih` untuk tiket, dan daftar kebutuhan token (bila ada) untuk ditanyakan.

## Tidak boleh
Memakai `color.base.*` langsung di CSS layar untuk menghindari keputusan token semantik. Menambah pengecualian supaya lolos.
