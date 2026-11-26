---
name: check-design-system
description: Memeriksa apakah token dan komponen yang ada mencukupi untuk sebuah tiket desain, dan mendaftar yang perlu dibuat sebagai pertanyaan sebelum dikerjakan. Bidang strategi; dipakai /validate-tiket. Use when asked whether the design system covers a ticket; kata kunci - kecukupan sistem desain, token kurang, komponen baru.
---
**Bidang:** strategi dan struktur · **Peran (tim):** Information Architect · **Dipakai di:** `/validate-tiket` langkah 6

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md` (→ Selalu berhenti dan tanya), `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Token dan Style Dictionary), dan di repo prototipe `docs/design/kaidah/sistem-desain.md`.

## Masukan
Hasil `inventory-screens`, mockup/rujukan bila ada, `tokens/*.json` dan `prototypes/shared/components.css` di `origin/<utama>`.

## Langkah
1. Dari tiap layar, tulis kebutuhan: warna (peran, bukan nilai), jarak, ukuran huruf, radius, gerak, dan komponen beserta variannya.
2. Cocokkan dengan yang ada:
   | Kebutuhan | Token/komponen yang ada | Cukup? | Bila kurang: usul |
   |---|---|---|---|
   | Warna peringatan lembut | `color.feedback.warning-bg` | cukup | |
   | Tombol bahaya | tidak ada varian | **kurang** | varian `.tombol--bahaya` + token `color.action.danger` |
3. Mockup memakai nilai yang **tidak ada** di token (warna atau jarak di luar skala) → itu "kurang", bukan alasan menulis nilai mentah. Usulkan token terdekat yang sudah ada lebih dulu.
4. Untuk tiap usul, tulis dampaknya: tiket lain yang ikut berubah, dan apakah perlu dibangun untuk Android dan iOS.
5. Usul komponen baru diperiksa terhadap aturan "kapan komponen masuk `shared/`" di `sistem-desain.md`: dipakai satu tiket saja → cukup di CSS layar tiket.
6. Susun daftar **kurang** menjadi satu pertanyaan untuk user (ringkasan + satu saran per butir). Validasi **tidak** membuat token/komponen; keputusannya dipakai `/develop-tiket` langkah 5.

## Keluaran
Bagian **Kecukupan sistem desain** di laporan validasi. Ada butir "kurang" → keputusan paling tinggi **Layak dengan catatan**.

## Tidak boleh
Menambah atau mengubah `tokens/` dan `prototypes/shared/`. Itu tindakan berhenti-dan-tanya, dan dikerjakan `build-tokens` / `build-components` setelah disetujui.
