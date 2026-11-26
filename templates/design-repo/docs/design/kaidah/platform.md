# Pedoman platform

> Berkas rujukan kaidah. Draf awal dari kerangka workflow; pemilik dan perawatnya ditetapkan tim (lihat README repo ini).
> Tingkat bukti rujukan di sini: **Sedang** (studi terbit dan pedoman resmi). Ini bukan bukti tentang pengguna aplikasi kita.
> Aturan pakai: setiap keputusan desain dan temuan evaluasi menyebut kaidah beserta nomor atau namanya.

Dipakai oleh: `benchmark-patterns`, `build-mockup`.

| Platform target | Pedoman resmi | Alamat |
|---|---|---|
| Android | Material Design 3 | https://m3.material.io/ |
| iOS | Human Interface Guidelines | https://developer.apple.com/design/human-interface-guidelines/ |
| Web | Pola umum web dan ARIA Authoring Practices Guide | https://www.w3.org/WAI/ARIA/apg/ |

## Cara memakai
1. Platform target dibaca dari memory project (lihat `setup-design`).
2. Sebelum menyusun mockup, cari komponen dan pola yang sepadan di pedoman platform itu. Tulis tautannya di `rencana.md`.
3. Prototipe **tidak meniru** komponen native: frame hanya patokan ukuran. Yang diikuti dari pedoman adalah pola (navigasi, letak aksi utama, ukuran target, perilaku kembali), bukan tampilan piksel.
4. Bila satu tiket menyasar lebih dari satu platform, perbedaan pola ditulis di "Catatan per platform" pada halaman handover.

## Ukuran frame awal
| Platform | Lebar × tinggi (px CSS) |
|---|---|
| Android | 360 × 800 |
| iOS | 393 × 852 |
| Web | 1440 × 900 |

Ukuran yang berlaku adalah yang tercatat di memory project; tabel ini hanya titik awal.

## Yang perlu dicek ke pedoman, bukan diingat
Angka dan aturan rinci (tinggi bilah, jarak aman, ukuran target minimum per platform) berubah antarversi pedoman. Agen membuka halaman pedomannya dan menautkannya, tidak menulis angka dari ingatan.
