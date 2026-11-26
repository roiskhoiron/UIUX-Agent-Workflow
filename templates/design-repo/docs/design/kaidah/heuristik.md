# Heuristik kegunaan (sepuluh heuristik Nielsen)

> Berkas rujukan kaidah. Draf awal dari kerangka workflow; pemilik dan perawatnya ditetapkan tim (lihat README repo ini).
> Tingkat bukti rujukan di sini: **Sedang** (studi terbit dan pedoman resmi). Ini bukan bukti tentang pengguna aplikasi kita.
> Aturan pakai: setiap keputusan desain dan temuan evaluasi menyebut kaidah beserta nomor atau namanya.

Dipakai oleh: `evaluate-heuristics`, `critique-concepts`.
Sumber: Jakob Nielsen, "10 Usability Heuristics for User Interface Design", Nielsen Norman Group — https://www.nngroup.com/articles/ten-usability-heuristics/

| # | Heuristik | Pertanyaan saat memeriksa layar |
|---|---|---|
| H1 | Status sistem terlihat | Apakah pengguna tahu apa yang sedang terjadi (memuat, tersimpan, gagal) dalam waktu wajar? |
| H2 | Cocok dengan dunia nyata | Apakah kata dan urutan memakai bahasa pengguna, bukan istilah sistem? |
| H3 | Kendali dan kebebasan pengguna | Apakah ada jalan keluar yang jelas: batal, kembali, urungkan? |
| H4 | Konsistensi dan standar | Apakah hal yang sama tampil dan bekerja sama di semua layar, dan mengikuti pedoman platform? |
| H5 | Pencegahan galat | Apakah desain mencegah kesalahan sebelum terjadi (batasan, konfirmasi untuk tindakan berisiko)? |
| H6 | Mengenali, bukan mengingat | Apakah pilihan dan informasi terlihat, tanpa harus diingat dari layar lain? |
| H7 | Fleksibel dan efisien | Apakah ada jalan pintas untuk pengguna mahir tanpa membingungkan pemula? |
| H8 | Estetis dan minimalis | Apakah setiap elemen punya alasan? Informasi yang jarang perlu tidak bersaing dengan yang penting. |
| H9 | Membantu pulih dari galat | Apakah pesan galat menyebut masalahnya dengan bahasa biasa dan menawarkan jalan keluar? |
| H10 | Bantuan dan dokumentasi | Bila bantuan diperlukan, apakah mudah dicari dan berfokus pada tugas? |

## Tingkat keparahan temuan
Sumber: Nielsen, "Severity Ratings for Usability Problems" — https://www.nngroup.com/articles/how-to-rate-the-severity-of-usability-problems/

| Nilai | Arti | Tindakan di workflow |
|---|---|---|
| 0 | Bukan masalah kegunaan | Tidak dicatat |
| 1 | Kosmetik | Saran; dikerjakan bila ada waktu |
| 2 | Kecil | Saran dengan prioritas rendah |
| 3 | Besar | **Wajib** diperbaiki sebelum Ready To Review |
| 4 | Bencana | **Wajib**; tiket tidak boleh lanjut |

Keparahan dinilai dari tiga hal: seberapa sering terjadi, seberapa besar dampaknya, dan apakah pengguna bisa melewatinya sendiri.
Penilaian oleh agen berstatus **Hipotesis** sampai dikonfirmasi uji kegunaan dengan manusia.

## Format temuan
`<layar>?state=<state>` · H<n> · keparahan <0-4> · apa yang terlihat · saran perbaikan.
