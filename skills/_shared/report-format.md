# Format laporan dan dokumen

Dokumen kerja ditulis di platform dokumentasi project (`rules.md` → Platform dokumentasi; default: berkas Markdown di `docs/tickets/<KODE>/` repo prototipe, di branch tiket). Spesialis menulis berkas kerja sementara di `${TMPDIR:-/tmp}/uiux/<KODE>/` lalu menyerahkan path-nya ke SPV; SPV/Validator yang menggabungkan dan menulis dokumen akhir.

Gaya: Bahasa Indonesia, singkat padat, ramah pemula. Tabel dan diagram mermaid lebih dulu daripada paragraf. Tiap temuan menyebut **kaidah** dan **tingkat bukti** (`kaidah.md`). Tanpa kredensial dan tanpa data asli pengguna.

## Laporan validasi (`validasi.md`, `/validate-tiket`)
1. **Judul**: `Validasi UX-12 — judul singkat`, tanggal, nama user.
2. **Ringkasan**: tabel AC → status (Jelas / Kabur / Tidak ada).
3. **Keputusan**: satu kalimat tebal: **Layak**, **Layak dengan catatan**, atau **Tidak layak**, lalu alasan singkat.
4. **Ukuran tiket**: Kecil / Sedang / Besar + alasan + skill yang dijalankan dan yang dilewati (`size-design`).
5. **Rumusan masalah** (sedang/besar): siapa penggunanya, tugas yang ingin diselesaikan, hambatannya (`frame-problem`).
6. **Bahan desain**: mockup atau rujukan (tautan + tanggal baca) atau "tidak ada"; platform target dan ukuran frame.
7. **Layar dan komponen terdampak** (`inventory-screens`): tabel layar → baru/berubah → state yang dibutuhkan.
8. **Kecukupan sistem desain** (`check-design-system`): tabel kebutuhan → token/komponen yang ada → **cukup / kurang**. Yang kurang = daftar pertanyaan "berhenti dan tanya".
9. **Riset** (sesuai ukuran): ringkasan temuan dengan tingkat bukti; rinciannya di `riset.md`.
10. **Ketergantungan** (`find-related`): tiket terkait/blocking, tiket Mobile/Frontend yang diblokir tiket ini, PR terbuka yang menyentuh layar/token/komponen yang sama.
11. **Temuan**: ref dokumen yang dibaca (hasil sinkron), pertanyaan terbuka, checklist tindak lanjut (`- [ ] ...`).

Validasi ulang (tiket kembali ke Todo): laporan berbentuk **delta** dari validasi sebelumnya + bagian **Yang ditolak** (tiap poin: sumber komentar, golongan, saran tugas).

## Hasil riset (`riset.md`)
Satu bagian per skill riset yang jalan. Tiap temuan satu baris tabel:

| Temuan | Sumber (tautan) | Tingkat bukti | Akibat untuk desain |
|---|---|---|---|

Ditutup dengan **Yang belum diketahui** dan **Yang perlu manusia** (wawancara, uji kegunaan: panduannya dilampirkan, hasilnya belum ada).

## Rencana desain (`rencana.md`, `/develop-tiket` langkah 2)
| Bagian | Isi | Pembaca |
|---|---|---|
| Tujuan dan AC | apa yang dianggap selesai | SPV, Reviewer |
| Acuan tiket | link + ref: laporan validasi, mockup, contract, riset | semua |
| Perjalanan pengguna | langkah, tujuan, titik sulit (`map-journey`) | Desainer visual |
| Struktur dan navigasi | arsitektur informasi (`structure-ia`) | Desainer visual, Prototyper |
| Alur pengguna | diagram mermaid (`write-flow`); tiap simpul = layar atau state | Prototyper, QA |
| Daftar layar dan state | tabel layar → state → kapan muncul → data contoh | Prototyper |
| Token dan komponen | yang dipakai, dan yang **baru** (sudah disetujui siapa, kapan) | Prototyper, Reviewer |
| Keputusan desain | tiap keputusan + kaidah + tingkat bukti | Reviewer, Lead UI/UX |
| Yang ditolak | hanya tiket yang kembali ke Todo: tiap poin → nomor tugas | semua |
| Tugas bernomor | urutan, pemilik, batas berkas | spesialis |
| Yang perlu diuji | keputusan berbukti Lemah/Hipotesis | UX Researcher |
| Pertanyaan terbuka | yang belum terjawab | SPV, user |

Tiket kecil: Tujuan, Acuan, Daftar layar dan state, dan Tugas saja.

## Arah konsep (`konsep.md`, tiket besar)
1. Tabel perbandingan tiga arah: A konvensional, B perbaikan, C berani → gagasan inti, tautan mockup, kaidah yang diikuti, **kaidah yang dilanggar + imbalannya**, risiko.
2. Kritik tiap arah terhadap kaidah (`critique-concepts`), dengan tingkat bukti.
3. **Rekomendasi agen** + risikonya.
4. **Keputusan Lead UI/UX**: arah terpilih, oleh siapa, tanggal, alasan (diisi setelah manusia memilih; kosong = belum boleh lanjut ke mockup final).

## Laporan evaluasi (`desain.md`, `/develop-tiket` langkah 7)
1. **Judul**: `Evaluasi UX-12 — judul singkat`, tanggal, nama user.
2. **Keputusan**: kalimat tebal **Siap review** atau **Belum siap** + alasan.
3. **Ringkasan**: tabel pemeriksaan → hasil.
   | Pemeriksaan | Skill | Hasil |
   |---|---|---|
   | Tiap state terbuka tanpa error | `test-states` | 5/5 lulus |
   | Sinkron dengan mockup | `sync-mockup` | 4 sama, 1 diputuskan Lead |
   | Lint token | `lint-tokens` | bersih |
   | Aksesibilitas | `check-a11y-live` | 0 temuan mesin; pembaca layar belum diuji |
   | Heuristik | `evaluate-heuristics` | 2 temuan (keparahan 2) |
4. **Tiap layar dan state**: tabel layar → state → alamat → screenshot (`img/<layar>--<state>.png`) → mockup padanan → sama/beda.
5. **Selisih dengan mockup**: tiap selisih digolongkan (struktur / teks / token / render huruf / lainnya) → tindakan (diperbaiki / diabaikan / **menunggu Lead UI/UX**).
6. **Temuan**: tabel lokasi (`<layar>?state=<state>`) → kaidah → keparahan → tingkat bukti → apa yang terlihat → saran → status (diperbaiki / terbuka).
7. **Batas pemeriksaan**: yang tidak bisa diperiksa mesin atau agen (pembaca layar, uji dengan pengguna), supaya tidak dianggap lulus.
8. **Jejak**: branch + commit, alamat pratinjau, PR.

Temuan **wajib** (keparahan 3 atau 4, WCAG tingkat A/AA, state tidak terbuka, nilai mentah) harus selesai sebelum Ready To Review.

## Laporan audit (`/audit-issue`)
Satu dokumen per audit, ditulis di `${TMPDIR:-/tmp}/uiux/audit/<slug>/laporan.md` (audit tidak menulis ke repo), lalu dipublikasikan ke platform dokumentasi bila bukan `repo`, atau diserahkan ke user sebagai berkas.
1. **Ringkasan untuk awam** (3–5 kalimat): apa yang ditanyakan, jawabannya, saran utama.
2. **Permintaan asli** + daftar lampiran.
3. **Temuan per pertanyaan**, tiap klaim dengan bukti (screenshot aplikasi, alamat state prototipe, tautan mockup).
4. **Perbandingan aplikasi vs prototipe vs mockup**: tabel `Layar/state | Aplikasi | Prototipe | Mockup | Beda? | Golongan`.
5. **Temuan heuristik dan aksesibilitas** pada aplikasi yang berjalan.
6. **Akar masalah** + keyakinan (**pasti** / **kuat** / **dugaan**): desain yang salah, implementasi yang menyimpang, atau prototipe yang tertinggal.
7. **Saran langkah berikutnya** + **saran tiket** (tidak dibuat): judul, deskripsi, AC, untuk tim mana (desain / Mobile / Frontend).
8. **Cara audit**: versi aplikasi, perangkat/ukuran layar, alat, hal yang tidak bisa diperiksa.

## Catatan rilis (`docs/rilis/vX.Y.Z.md`, `/branch-manager`)
1. Versi + ref asal (tag sebelumnya → commit rilis).
2. **Perubahan token**: tabel token → sebelum → sesudah → jenis (**baru** / **berubah** / **dihapus**) → tiket. Dihapus atau berganti nama = **perubahan yang memutus**: ditulis di paling atas beserta penggantinya.
3. **Perubahan komponen bersama**: komponen → perubahan → tiket.
4. **Tiket yang terbit**: KODE → judul → alamat prototipe → halaman handover.
5. **Untuk developer**: berkas yang perlu diambil ulang (`build/css`, `build/android`, `build/ios`).

## Halaman handover (`docs/tiket/<KODE>.html`)
Dibuat `python3 tools/handover.py KODE`, lalu bagian bertanda `ISI` ditulis agen (`write-docs-page`): tujuan, kapan tiap state muncul, token yang dipakai (tandai yang baru), perilaku, catatan per platform. Tidak boleh ada `ISI` tersisa saat PR ditandai siap review.

## Komentar tiket
Ditulis seperti rekan satu tim yang sopan, dan bisa dipahami pembaca awam (PM, QA, bisnis), bukan hanya desainer.

- Orang pertama **aku**, hangat dan to the point. Hindari "Agen telah…", kata kaku, emoji berlebihan.
- **Bahasa awam**: kalimat pendek. Hindari istilah (state, token, heuristik, WCAG, PR); kalau terpaksa, beri arti singkat dalam kurung.
- **Sapaan**: pakai sapaan yang sudah dipakai tim untuk orang itu. Belum ada contoh → **Kak <nama depan>**. Jangan menebak mas/mba dari nama.
- Baris pertama **selalu** memuat tautan: laporan (validasi) atau pratinjau prototipe (Ready To Review).
- Kabar kurang enak disampaikan jujur tapi lembut, dengan alasan dan jalan keluar.

**Contoh, validasi layak dengan catatan**
```
Halo Kak Rina, aku sudah cek tiket ini ya. Laporan lengkapnya di sini: <link validasi.md>
Tiket ini bisa mulai dikerjakan. Ada satu hal yang perlu keputusan: layar ini butuh satu warna peringatan baru yang belum ada di kumpulan warna kita. Boleh aku tambahkan, atau pakai yang sudah ada?
Tiketnya aku pindah ke In Progress. Terima kasih 🙏
```

**Contoh, tidak layak**
```
Halo Kak Dimas, hasil pengecekanku ada di sini: <link validasi.md>
Untuk sementara tiket ini belum bisa aku lanjutkan, karena belum ada gambar rancangan layarnya dan tujuan fiturnya masih bisa ditafsirkan dua cara. Daftar yang perlu dilengkapi ada di laporan.
Tiketnya aku biarkan di Todo dulu. Begitu lengkap, kabari aku ya.
```

**Contoh, Ready To Review**
```
Halo Kak Sari, rancangan untuk tiket ini sudah bisa dicoba di sini: <alamat pratinjau prototipe>
Semua keadaan layar (kosong, sedang memuat, berhasil, gagal, tanpa internet) bisa dibuka satu per satu dari halaman itu.
Panduan untuk developer: <link halaman handover> · Perubahan berkas: <link PR>
Ada satu selisih kecil dengan gambar rancangan (bayangan kartu) yang perlu keputusan Kakak; rinciannya di laporan. Kalau ada yang kurang pas, tinggal kabari aku.
```

Kirim lewat adapter platform (`rules.md` → Platform tiket). Tanpa platform → tulis komentarnya di chat untuk user.
