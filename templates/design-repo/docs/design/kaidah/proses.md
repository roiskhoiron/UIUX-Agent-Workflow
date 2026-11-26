# Proses desain

> Berkas rujukan kaidah. Draf awal dari kerangka workflow; pemilik dan perawatnya ditetapkan tim (lihat README repo ini).
> Tingkat bukti rujukan di sini: **Sedang** (studi terbit dan pedoman resmi). Ini bukan bukti tentang pengguna aplikasi kita.
> Aturan pakai: setiap keputusan desain dan temuan evaluasi menyebut kaidah beserta nomor atau namanya.

Dipakai oleh: `size-design`, `frame-problem`.

| Rujukan | Isi | Alamat |
|---|---|---|
| ISO 9241-210:2019 | Desain berpusat pada manusia untuk sistem interaktif | https://www.iso.org/standard/77520.html |
| Double Diamond | Empat tahap: Discover, Define, Develop, Deliver | https://www.designcouncil.org.uk/our-resources/the-double-diamond/ |

## Empat kegiatan desain berpusat pada manusia (ISO 9241-210)
1. Memahami dan menetapkan konteks pemakaian.
2. Menetapkan kebutuhan pengguna.
3. Menghasilkan solusi desain.
4. Mengevaluasi desain terhadap kebutuhan.

Kegiatan ini berulang: hasil evaluasi kembali ke langkah sebelumnya sampai kebutuhan terpenuhi.

## Padanan di workflow
| Double Diamond | Skill | Flow |
|---|---|---|
| Discover | `review-literature`, `benchmark-patterns`, `read-analytics`, `plan-interview` | `/validate-tiket` |
| Define | `frame-problem`, `synthesize-research`, `size-design` | `/validate-tiket` |
| Develop | `map-journey`, `structure-ia`, `explore-concepts`, `build-mockup`, bidang prototipe | `/develop-tiket` |
| Deliver | bidang evaluasi, `write-docs-page`, `publish-docs` | `/develop-tiket`, `/rilis-tiket` |

## Ukuran tiket menentukan kedalaman
Tidak semua tiket melewati dua berlian penuh. `size-design` menetapkan ukuran, dan ukuran menentukan skill yang dilewati (tabel di `skills/_shared/skillset.md` pada repo workflow).
