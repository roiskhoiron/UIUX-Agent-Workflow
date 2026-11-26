---
name: build-mockup
description: Menyusun mockup tiap layar dan tiap state sebuah tiket di platform desain (default FigCraft), memakai variabel yang disinkronkan dari token, lalu mengekspornya sebagai pembanding prototipe. Dipakai /develop-tiket. Use when asked to build mockups or screens in the design tool; kata kunci - buat mockup, mockup layar, FigCraft, Figma.
---
**Bidang:** mockup dan prototipe · **Alat:** platform desain · **Peran (tim):** Desainer visual · **Dipakai di:** `/develop-tiket` langkah 4

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Platform desain, Sinkron mockup dan prototipe), `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/hukum-ux.md`, `docs/design/kaidah/platform.md`.

## Masukan
Tabel layar dan state di `rencana.md`; arah terpilih di `konsep.md` (tiket besar); `tokens/*.json`; ukuran frame dari memory project.

## Langkah
1. Kunci sesi `design:<berkas>` (`design-lock.sh`, owner `<KODE>-desainer1`).
2. **Variabel = token.** Pastikan variabel warna, jarak, radius, dan huruf di berkas desain sama dengan `tokens/` (git adalah acuan). Berbeda → sinkronkan **dari** token; jangan mengubah `tokens/` supaya cocok dengan mockup.
3. Satu frame per **layar × state**, seukuran frame platform target, diberi nama persis `<layar>--<state>` (mis. `masuk--gagal`). Frame tidak menggambar bilah status atau komponen native.
4. Susun dari komponen yang ada. Tiap keputusan tata letak menyebut kaidahnya di catatan frame atau `rencana.md` (kedekatan untuk pengelompokan, Fitts untuk letak aksi utama, Hick untuk jumlah pilihan, pedoman platform untuk pola).
5. Teks di mockup = teks final dari `write-microcopy` bila sudah ada; belum → teks sementara ditandai, bukan lorem ipsum.
6. Butuh nilai di luar token atau komponen baru → **berhenti dan tanya** (`rules.md`); jangan menambah gaya lokal diam-diam.
7. **Ekspor** tiap frame PNG **1x** ke `${TMPDIR:-/tmp}/uiux/<KODE>/mockup/<layar>--<state>.png`. Catat tautan tiap frame di tabel layar dan state `rencana.md`.
8. Lepas kunci sesi; lapor ke SPV: jumlah frame, tautan, dan pertanyaan terbuka.

Tiket datang dengan mockup jadi: periksa kelengkapan state terhadap tabel; state yang tidak ada dibuat mengikuti gaya mockup itu, atau ditanyakan.

## Keluaran
Mockup per layar dan state + PNG pembanding.

## Tidak boleh
Mengubah halaman/berkas desain milik tiket lain. Menghapus frame lama (arsipkan dengan awalan nama). Menyetujui visual sendiri.
