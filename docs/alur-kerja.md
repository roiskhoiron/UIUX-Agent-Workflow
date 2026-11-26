# Alur kerja

Empat skill flow tetap, dari **Todo sampai Ready To Review**, dengan 38 skill khas UI/UX yang dipanggil sesuai ukuran tiket.

```mermaid
flowchart LR
  T[Todo] -->|/validate-tiket| I[In Progress] -->|/develop-tiket| R[Ready To Review]
  R -->|manusia: setuju visual + merge| D[Done]
  R -->|/rilis-tiket: ditolak| T
  D -->|/rilis-tiket: pastikan terbit| S[Situs dokumentasi]
  S -->|/branch-manager --rilis| V[Tag vX.Y.Z]
```

Agen hanya memindah tiket ke Todo, In Progress, dan Ready To Review. **Done, persetujuan visual, dan merge selalu oleh manusia.**

## Platform tiket

Workflow tidak menetapkan platform tiket. Saat perintah pertama di sebuah project, agen bertanya: **Jira**, **GitHub Projects**, **GitLab Issue Board**, atau **tanpa platform**, lalu menyimpannya di memory project. Bingung memilih → agen menyarankan board bawaan host git repo prototipe. Setelah itu agen menanyakan id/label status Todo, In Progress, dan Ready To Review yang boleh ia pakai (sekali per project).

## `/validate-tiket KODE... [--solo|--tim]`

Cek tiket desain layak dikerjakan.

| Langkah | Skill | Hasil |
| --- | --- | --- |
| Prasyarat | `setup-board`, `setup-docs`, `/setup-design`, `sync-docs` | Pengaturan project tercatat |
| Baca tiket | `read-ticket` | AC, tautan mockup; deteksi jejak (validasi ulang) |
| Ukuran | `/size-design` | Kecil / Sedang / Besar + skill yang jalan |
| Riset sesuai ukuran | `/frame-problem`, `/review-literature`, `/benchmark-patterns`, `/read-analytics`, `/plan-interview`, `/synthesize-research` | `riset.md`, tiap temuan dengan tingkat bukti |
| Layar dan sistem desain | `/inventory-screens`, `/check-design-system` | Layar × state terdampak; token/komponen yang kurang |
| Ketergantungan | `find-related` | Tiket dan PR yang bersinggungan |
| Laporan dan keputusan | `write-report`, `post-decision` | `validasi.md`, komentar tiket, In Progress atau tetap Todo |

Keputusan: **Layak**, **Layak dengan catatan** (mis. ada token yang kurang: jadi pertanyaan), atau **Tidak layak** (AC kabur, bertabrakan dengan tiket lain). Mode `--tim` membagi riset ke UX Researcher, struktur ke Information Architect, dan ketergantungan ke PjM.

## `/develop-tiket KODE... [--solo|--tim] [--batch]`

Sebelas langkah. Mockup dibuat lebih dulu, lalu diubah menjadi prototipe, dan keduanya disinkronkan sebelum review.

```mermaid
flowchart TD
  A["1 Sinkron dokumen, baca tiket, gerbang validasi"] --> B["2 Perjalanan pengguna, struktur, alur"]
  B --> C{"Tiket besar?"}
  C -- "Ya" --> D["3 Tiga arah konsep dan kritik"]
  D --> E(["Lead UI/UX memilih arah"])
  E --> F["4 Mockup di platform desain"]
  C -- "Tidak" --> F
  F --> G["5 Token dan kerangka prototipe"]
  G --> H["6 Komponen, layar, state, interaksi"]
  H --> I["7 Sinkron dengan mockup dan uji tiap state"]
  I --> J["8 Review diff dan screenshot"]
  J -- "revisi" --> H
  J --> K["9 Halaman dokumentasi, pratinjau, PR"]
  K --> L["10 Komentar tiket"]
  L --> M["11 Ready To Review"]
```

| # | Langkah | Siapa | Skill | Hasil |
| --- | --- | --- | --- | --- |
| 1 | Sinkron dokumen terbaru, baca tiket, laporan validasi, hasil riset | SPV | `gate-validation` | Gerbang validasi lolos dan Acuan tiket |
| 2 | Worktree dan branch tiket, perjalanan pengguna, struktur, alur | Planner, Information Architect | `setup-worktree`, `/map-journey`, `/structure-ia`, `/write-flow` | `rencana.md`, Draft PR |
| 3 | Tiket besar: tiga arah konsep, kritik terhadap kaidah, manusia memilih | Desainer visual, Reviewer | `/explore-concepts`, `/critique-concepts` | Arah terpilih beserta alasannya |
| 4 | Mockup tiap layar di platform desain | Desainer visual | `/build-mockup` | Mockup per layar dan state |
| 5 | Token, folder prototipe, frame platform target | Prototyper | `/build-tokens`, `/scaffold-prototype` | `tokens.css` dan kerangka prototipe |
| 6 | Komponen, layar, state tiap case, interaksi, teks, gerak | Prototyper, Penulis UX | `/build-components`, `/build-screens`, `/wire-states`, `/wire-interactions`, `/write-microcopy`, `/design-motion` | Prototipe dengan alamat per state |
| 7 | Bandingkan dengan mockup, uji tiap state, aksesibilitas, lint token, heuristik | QA | `/sync-mockup`, `/test-states`, `/check-a11y-live`, `/lint-tokens`, `/evaluate-heuristics`, `/walkthrough-cognitive` | `desain.md` dengan kaidah per temuan |
| 8 | Review diff dan screenshot tiap state terhadap AC | Reviewer | `review-code` | Lolos atau daftar revisi |
| 9 | Halaman dokumentasi tiket, pratinjau, PR siap review | Release | `/write-docs-page`, `/deploy-preview`, `open-pr` | Tautan pratinjau dan PR |
| 10 | Rangkum tautan tiap state, halaman dokumentasi, dan PR | Release | `post-summary` | Komentar tiket |
| 11 | Geser tiket | Release | `move-ticket` | Ready To Review |

- **Tiket kecil boleh dibalik**: perubahan dikerjakan langsung di prototipe, lalu mockup disinkronkan.
- **Token atau komponen kurang** → agen berhenti dan bertanya sebelum membuatnya.
- `--solo`: satu sesi menjalankan semua peran berurutan. `--tim`: dibagi ke spesialis (hanya Claude Code; agen lain jatuh ke solo). Tanpa flag: tiket kecil solo, selain itu tim.
- `--batch`: beberapa tiket direncanakan bersama, tetapi tetap satu worktree, satu prototipe, dan satu PR per tiket.

## `/rilis-tiket KODE...`

Tindak lanjut feedback untuk tiket Ready To Review atau Done.

| Keadaan | Tindakan | Skill |
| --- | --- | --- |
| PR sudah di-merge manusia | Pastikan token terbangun dan situs terbit di alamat tetap; tetapkan metrik; komentar untuk developer | `/build-tokens` (periksa), `/publish-docs`, `/define-metrics` |
| Ditolak | Minta izin user → Todo + komentar arahan | `read-feedback` |
| Disetujui dengan revisi kecil | Revisi prototipe dan mockup, evaluasi ulang | `/revise-prototype` |
| Diminta uji kegunaan | Siapkan skenario → **manusia** menguji → olah hasil | `/plan-usability-test`, `/synthesize-research` |

## `/branch-manager --rilis KODE`

Rilis token dan komponen per versi, supaya developer Mobile dan Frontend punya titik yang pasti untuk mengambil `build/`. Agen melacak tiket sejak tag terakhir, menulis tabel token baru/berubah/dihapus (dihapus atau berganti nama = perubahan yang memutus), memeriksa hasil bangun, menulis catatan rilis `docs/rilis/vX.Y.Z.md` lewat PR, lalu **setelah PR di-merge manusia** memeriksa situs (`/publish-docs`) dan membuat tag `vX.Y.Z`. Skill: `read-feedback`, `/build-tokens`, `/publish-docs`, `write-release-notes`.

## `/audit-issue "teks" [--solo|--tim] [lampiran...]`

Menelusuri keluhan yang belum jadi tiket, **hanya-baca**: tangkap aplikasi yang berjalan (`/capture-live`), bandingkan dengan prototipe dan mockup (`/compare-design`), nilai dengan heuristik dan aksesibilitas (`/evaluate-heuristics`, `/check-a11y-live`), baca data pemakaian bila ada (`/read-analytics`). Tiap selisih diberi arah: **aplikasi menyimpang**, **prototipe tertinggal**, atau **mockup tertinggal**. Hasil: satu laporan dengan saran tiket (tidak dibuat).

## Kedalaman mengikuti ukuran tiket

| Ukuran | Contoh | Skill riset yang jalan | Eksplorasi konsep |
| --- | --- | --- | --- |
| Kecil | Ubah teks, perbaiki jarak atau warna | Tidak ada | Tidak |
| Sedang | Layar baru dengan pola yang sudah ada | `/benchmark-patterns` saja | Tidak, kecuali diminta |
| Besar | Alur baru, komponen baru, atau perombakan tampilan | Semua | Ya, tiga arah |

## 38 skill khas UI/UX

Tiap skill bisa dipanggil langsung, tetapi biasanya dipanggil oleh flow. Nama tanpa garis miring di tabel flow di atas (`setup-board`, `read-ticket`, `open-pr`, …) adalah **langkah bersama** dengan workflow Mobile, bukan skill terpisah; definisinya di `skills/_shared/skillset.md`.

### Riset dan literatur (8)
| Skill | Tugas |
| --- | --- |
| `/frame-problem` | Merumuskan masalah: siapa penggunanya, tugas apa yang ingin diselesaikan, dan apa hambatannya |
| `/review-literature` | Mencari studi dan pedoman yang relevan, lalu merangkumnya dengan tautan sumber dan tingkat bukti |
| `/benchmark-patterns` | Membandingkan pola di produk sejenis dan di pedoman platform |
| `/read-analytics` | Membaca data pemakaian yang disediakan: corong, titik putus, dan layar yang jarang dibuka |
| `/plan-interview` | Menyusun panduan wawancara tanpa pertanyaan yang mengarahkan |
| `/plan-usability-test` | Menyusun skenario tugas, kriteria berhasil, dan kuesioner System Usability Scale |
| `/synthesize-research` | Mengelompokkan catatan dan transkrip menjadi temuan bertingkat bukti |
| `/define-metrics` | Menetapkan ukuran keberhasilan desain memakai kerangka HEART |

### Strategi dan struktur (6)
| Skill | Tugas |
| --- | --- |
| `/size-design` | Menentukan ukuran tiket dan skill yang dijalankan |
| `/map-journey` | Memetakan perjalanan pengguna: langkah, tujuan, dan titik sulit |
| `/structure-ia` | Menyusun arsitektur informasi dan navigasi, beserta rencana card sorting bila perlu |
| `/write-flow` | Menulis alur pengguna sebagai diagram di dokumen |
| `/inventory-screens` | Mendaftar layar dan komponen yang terdampak |
| `/check-design-system` | Memeriksa kecukupan komponen dan mendaftar yang perlu dibuat |

### Mockup dan prototipe (12)
| Skill | Tugas | Alat |
| --- | --- | --- |
| `/setup-design` | Memastikan platform desain, platform target, dan ukuran frame tercatat di memory project | Tidak ada |
| `/explore-concepts` | Menyusun tiga arah konsep: satu konvensional, satu perbaikan, satu berani | Platform desain |
| `/build-mockup` | Menyusun mockup layar | Platform desain |
| `/build-tokens` | Membangun token menjadi CSS untuk prototipe dan berkas untuk tiap platform | Style Dictionary |
| `/scaffold-prototype` | Membuat folder prototipe tiket, frame platform target, dan halaman daftar state | Tidak ada |
| `/build-components` | Menulis komponen HTML dan CSS dari token, dengan memakai ulang komponen bersama | Tidak ada |
| `/build-screens` | Menyusun layar dari komponen | Tidak ada |
| `/wire-states` | Menulis state tiap case beserta alamatnya | Vanilla JS |
| `/wire-interactions` | Menulis interaksi dan perpindahan layar | Vanilla JS |
| `/write-microcopy` | Menulis teks antarmuka: label, pesan error, dan keadaan kosong | Tidak ada |
| `/design-motion` | Menetapkan transisi dan umpan balik gerak, beserta durasinya | CSS |
| `/revise-prototype` | Merevisi prototipe dan mockup sesuai feedback | Platform desain dan kode |

### Evaluasi (9)
| Skill | Tugas |
| --- | --- |
| `/critique-concepts` | Mengkritik tiap arah konsep terhadap kaidah, lalu memberi rekomendasi dan risikonya |
| `/sync-mockup` | Membandingkan screenshot prototipe dengan mockup pada tiap state |
| `/test-states` | Membuka tiap alamat state dengan Playwright, mengambil screenshot, dan memastikan tidak ada error |
| `/lint-tokens` | Mencari nilai warna atau ukuran mentah di CSS yang tidak lewat token |
| `/check-a11y-live` | Memeriksa aksesibilitas pada halaman: kontras, urutan fokus, dan nama elemen |
| `/evaluate-heuristics` | Menilai layar dengan sepuluh heuristik Nielsen dan memberi tingkat keparahan tiap temuan |
| `/walkthrough-cognitive` | Menelusuri tugas langkah demi langkah dari sudut pandang pengguna baru |
| `/capture-live` | Mengambil screenshot aplikasi yang berjalan |
| `/compare-design` | Membandingkan screenshot aplikasi dengan prototipe dan mockup |

### Handoff dan dokumentasi (3)
| Skill | Tugas |
| --- | --- |
| `/write-docs-page` | Menulis halaman handover tiket dan menambahkan tiket ke beranda |
| `/deploy-preview` | Memastikan pratinjau PR terbit di `preview/<KODE>/`, lalu memeriksa bahwa tiap alamat state terbuka |
| `/publish-docs` | Setelah merge, memeriksa bahwa GitHub Pages menerbitkan prototipe dan halaman handover di alamat tetapnya |

## Kaidah dan tingkat bukti

Agen bekerja dari delapan rumpun kaidah (berkas rujukan di `docs/design/kaidah/` repo prototipe), dan tiap temuan diberi tingkat bukti: **Kuat** (riset dan data pengguna aplikasi ini), **Sedang** (studi terbit, pedoman resmi), **Lemah** (praktik umum), **Hipotesis** (penilaian agen). Tiga aturan: klaim literatur bertaut ke sumbernya, agen tidak berpura-pura menjadi pengguna, dan riset dengan manusia dikerjakan manusia. Rincian: `skills/_shared/kaidah.md`.

---
[← kembali ke README](../README.md)
