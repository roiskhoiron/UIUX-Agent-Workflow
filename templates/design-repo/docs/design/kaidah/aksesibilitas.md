# Aksesibilitas (WCAG 2.2 tingkat AA)

> Berkas rujukan kaidah. Draf awal dari kerangka workflow; pemilik dan perawatnya ditetapkan tim (lihat README repo ini).
> Tingkat bukti rujukan di sini: **Sedang** (studi terbit dan pedoman resmi). Ini bukan bukti tentang pengguna aplikasi kita.
> Aturan pakai: setiap keputusan desain dan temuan evaluasi menyebut kaidah beserta nomor atau namanya.

Dipakai oleh: `build-components`, `check-a11y-live`.
Sumber: W3C, Web Content Accessibility Guidelines 2.2 — https://www.w3.org/TR/WCAG22/ · penjelasan tiap butir — https://www.w3.org/WAI/WCAG22/Understanding/

## Butir yang paling sering kena di prototipe
| Butir | Tingkat | Isi | Diperiksa `tools/a11y-check.cjs`? |
|---|---|---|---|
| 1.1.1 Konten non-teks | A | Gambar bermakna punya teks pengganti; hiasan `alt=""` | Ya (atribut alt) |
| 1.3.1 Info dan hubungan | A | Struktur (judul, daftar, tabel, label) ada di markup, bukan hanya tampilan | Tidak |
| 1.4.1 Penggunaan warna | A | Warna bukan satu-satunya penanda (galat disertai teks) | Tidak |
| 1.4.3 Kontras minimum | AA | Teks 4,5:1; teks besar (mulai 24 px, atau 18,66 px tebal) 3:1 | Ya |
| 1.4.11 Kontras non-teks | AA | Batas komponen dan penanda fokus 3:1 | Tidak |
| 2.1.1 Keyboard | A | Semua fungsi bisa dijalankan dengan keyboard | Sebagian (urutan Tab) |
| 2.4.3 Urutan fokus | A | Urutan fokus mengikuti urutan makna | Ya (lompatan ke atas, tabindex positif) |
| 2.4.7 Fokus terlihat | AA | Penanda fokus keyboard terlihat | Tidak |
| 2.5.8 Ukuran target (minimum) | AA | Target minimal 24 × 24 px CSS, dengan pengecualian | Ya |
| 3.3.1 Identifikasi galat | A | Galat dijelaskan dengan teks | Tidak |
| 3.3.2 Label atau instruksi | A | Kolom isian punya label | Ya |
| 4.1.2 Nama, peran, nilai | A | Elemen interaktif punya nama yang terbaca teknologi bantu | Ya (nama) |

Target sentuh di aplikasi mobile mengikuti pedoman platform, yang lebih besar dari batas WCAG: token `size.target.min` (48) dipakai untuk semua elemen yang bisa ditekan.

## Batas alat
`a11y-check.cjs` hanya saringan mesin. Yang **tidak** bisa diperiksanya dan tetap dikerjakan manusia: pembaca layar (TalkBack, VoiceOver), makna teks pengganti, urutan baca, dan apakah alur bisa diselesaikan tanpa melihat.
Prototipe HTML tidak membuktikan aksesibilitas aplikasi native: catatan per platform di halaman handover menyebut padanannya.

## Format temuan
`<layar>?state=<state>` · WCAG <butir> · elemen · apa yang salah · saran.
