---
name: build-screens
description: Menyusun layar prototipe dari komponen - markup tiap layar dengan satu blok per case, di dalam frame platform target. Dipakai /develop-tiket. Use when asked to build prototype screens from components or mockups; kata kunci - susun layar, layar prototipe, slicing mockup.
---
**Bidang:** mockup dan prototipe · **Alat:** tidak ada · **Peran (tim):** Prototyper · **Dipakai di:** `/develop-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Bentuk prototipe), dan di repo prototipe `docs/pola.html`.

## Masukan
Mockup tiap layar dan state (PNG + tautan frame), tabel layar dan state di `rencana.md`, komponen dari `build-components`.

## Langkah
1. **Cek silang dulu** (sekali per tiket): kirim ke SPV daftar layar × state yang akan dibuat, komponen dan token yang dipakai, dan hal di mockup yang tidak terjawab (jarak, teks, perilaku saat teks panjang). Tunggu jawaban; jangan menebak tata letak.
2. Sunting `prototypes/<KODE>/<layar>.html`:
   - Semua isi layar di dalam `<main class="frame">`; ukuran frame tidak diubah di sini (sumbernya `tiket.json`).
   - **Markup tetap di HTML**, supaya developer bisa membacanya. Bagian yang hanya tampil di case tertentu ditandai atribut (`data-untuk="<state>"` atau `data-bagian="<nama>"`) dan disembunyikan dengan `hidden`; yang menampilkannya adalah `render` (`wire-states`).
   - Bagian yang sama di semua case (bilah atas, form) ditulis sekali, bukan disalin per case.
3. Tata letak khas layar di `<layar>.css`, hanya token. Isi yang lebih tinggi dari frame menggulung di dalam frame.
4. Struktur, urutan, dan teks mengikuti mockup. Selisih yang disengaja (mockup tidak bisa diwujudkan, atau melanggar aksesibilitas) dicatat untuk `sync-mockup`, bukan didiamkan.
5. Semua tautan relatif; pindah layar memakai `href="<layar-lain>.html?state=<state>"`.
6. Periksa cepat: buka tiap layar (`node tools/test-states.cjs <KODE>`), `python3 tools/lint-tokens.py prototypes/<KODE>`.
7. Commit per layar: `design: <KODE> layar <id>`, push.

## Keluaran
Markup dan gaya tiap layar, siap diberi state.

## Tidak boleh
Menyalin markup ke berkas terpisah per state (satu layar = satu berkas HTML). Menaruh gaya di atribut `style` selain ukuran frame.
