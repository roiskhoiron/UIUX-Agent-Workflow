# Kaidah, tingkat bukti, dan inovasi

Agen di workflow ini bekerja dari delapan rumpun kaidah UI/UX yang sudah mapan, bukan dari selera. **Setiap keputusan desain dan setiap temuan evaluasi menyebut kaidah yang mendasarinya.**

## Delapan rumpun
Berkas rujukan ada di **repo prototipe**: `docs/design/kaidah/<berkas>`. Sebuah skill hanya memuat berkas yang ia perlukan, supaya konteks tidak penuh oleh teori yang tidak dipakai.

| Rumpun | Berkas | Isi | Dipakai oleh |
|---|---|---|---|
| Heuristik kegunaan | `heuristik.md` | Sepuluh heuristik Nielsen, tingkat keparahan | `evaluate-heuristics`, `critique-concepts` |
| Hukum persepsi dan interaksi | `hukum-ux.md` | Gestalt, Fitts, Hick, Jakob, Tesler, peak-end | `build-mockup`, `critique-concepts` |
| Aksesibilitas | `aksesibilitas.md` | WCAG 2.2 tingkat AA | `build-components`, `check-a11y-live` |
| Pedoman platform | `platform.md` | Material Design, Human Interface Guidelines, pola web | `benchmark-patterns`, `build-mockup` |
| Proses desain | `proses.md` | ISO 9241-210, Double Diamond | `size-design`, `frame-problem` |
| Metode riset | `riset.md` | Jobs to Be Done, wawancara, uji kegunaan, SUS, HEART | semua skill riset |
| Sistem desain | `sistem-desain.md` | Atomic design, design tokens | `check-design-system`, `build-tokens` |
| Penulisan UX | `penulisan-ux.md` | Suara dan nada, pesan galat | `write-microcopy` |

Berkas belum ada di repo prototipe → salin kerangkanya dengan `init-design-repo.sh` (lihat `setup-design`), jangan menulis kaidah dari ingatan.

## Cara menyebut kaidah
| Jenis tulisan | Bentuk |
|---|---|
| Keputusan desain | "Aksi utama satu saja di layar ini (hukum Hick)." |
| Temuan evaluasi | `masuk?state=gagal` · H9 · keparahan 3 · pesan galat tidak menyebut langkah berikutnya |
| Temuan aksesibilitas | `masuk?state=kosong` · WCAG 1.4.3 · `.kolom__bantuan` · kontras 3,9:1 |
| Pelanggaran yang disengaja | "Arah C melanggar hukum Jakob (navigasi tidak lazim), dengan imbalan satu langkah lebih sedikit." |

Keputusan tanpa kaidah yang cocok ditulis jujur sebagai "pertimbangan agen" beserta alasannya.

## Literasi dan tingkat bukti
Rujukan tidak sama dengan bukti tentang pengguna aplikasi ini. Setiap temuan diberi salah satu dari empat tingkat:

| Tingkat | Sumber | Boleh dipakai untuk |
|---|---|---|
| **Kuat** | Riset dan data pemakaian dari pengguna aplikasi ini | Memutuskan desain |
| **Sedang** | Studi yang terbit dan pedoman platform resmi | Mendukung keputusan, dengan tautan sumber |
| **Lemah** | Praktik umum dan pola di produk sejenis | Bahan pertimbangan |
| **Hipotesis** | Persona, perkiraan, dan penilaian buatan agen | Bahan untuk diuji, bukan untuk memutuskan |

**Tiga aturan yang menjaganya:**
1. **Setiap klaim dari literatur bertaut ke sumbernya.** Klaim tanpa sumber ditulis sebagai pendapat agen. Agen **tidak mengarang** judul studi, nama penulis, atau angka; sumber yang tidak bisa dibuka saat ini ditandai "belum diperiksa".
2. **Agen tidak berpura-pura menjadi pengguna.** Persona, cognitive walkthrough, dan "uji kegunaan" yang disimulasikan agen selalu berstatus **Hipotesis**.
3. **Riset dengan manusia dikerjakan manusia.** Agen menyiapkan panduan wawancara dan skenario uji, lalu mengolah catatan dan transkrip yang diberikan kepadanya.

Keputusan yang hanya bersandar pada bukti Lemah atau Hipotesis boleh diambil, tetapi ditandai begitu di `rencana.md` dan masuk daftar "yang perlu diuji".

## Inovasi yang bisa dipertanggungjawabkan
Untuk tiket **besar**, agen mengusulkan **tiga arah konsep**, bukan satu. Arah baru diterima jika alasannya jelas, bukan karena berbeda.

| Arah | Sifat |
|---|---|
| A, konvensional | Mengikuti pola yang sudah dikenal pengguna dan pedoman platform; pembanding bagi dua arah lain. **Selalu ada.** |
| B, perbaikan | Pola yang dikenal, dengan satu atau dua perbaikan yang beralasan |
| C, berani | Menawar kaidah tertentu demi imbalan yang disebut jelas |

- **Arah yang melanggar kaidah harus menyebutnya**, bersama imbalannya.
- **Manusia yang memilih arah.** Agen memberi rekomendasi beserta risikonya; Lead UI/UX memutuskan. Sebelum ada pilihan, mockup final tidak dibuat.
