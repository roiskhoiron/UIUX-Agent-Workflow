---
name: synthesize-research
description: Mengelompokkan catatan dan transkrip riset (wawancara, uji kegunaan) yang diberikan manusia menjadi temuan bertingkat bukti. Bidang riset; dipakai /validate-tiket dan /rilis-tiket. Use when asked to synthesize research notes or interview transcripts; kata kunci - sintesis riset, olah transkrip, affinity mapping, temuan riset.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/validate-tiket` langkah 5 (tiket besar), `/rilis-tiket` langkah 3d

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/riset.md`.

## Masukan
Catatan, transkrip, atau rekaman hasil wawancara/uji kegunaan **dari manusia**, plus hasil `review-literature`, `benchmark-patterns`, `read-analytics` tiket itu. Tidak ada bahan dari manusia → sintesis hanya atas literatur, pola, dan data; sebut itu di judul bagian.

## Langkah
1. Pecah bahan menjadi **pengamatan** satu kalimat, tiap pengamatan dengan sumbernya (peserta P1..Pn, bukan nama).
2. Kelompokkan pengamatan yang serupa; beri tiap kelompok judul berupa pernyataan ("Peserta tidak melihat tombol simpan"), bukan topik ("Tombol").
3. Tiap kelompok → satu temuan:
   | Temuan | Dasar | Jumlah (mis. 4 dari 5 peserta) | Tingkat bukti | Akibat untuk desain |
   |---|---|---|---|---|
   Dari pengguna aplikasi ini = **Kuat**; tetapi satu peserta saja, atau bahan tangan kedua → sebut batasnya.
4. Pisahkan **yang dikatakan** dari **yang dilakukan**; bila bertentangan, tulis keduanya.
5. Uji kegunaan: tabel tugas × peserta (berhasil / dengan bantuan / gagal) dan skor SUS beserta jumlah peserta. Skor dari sedikit peserta ditulis sebagai petunjuk, bukan ukuran pasti.
6. Tutup dengan **Yang belum diketahui** dan saran: perubahan desain (→ `revise-prototype` atau tiket baru) dan riset lanjutan.

## Keluaran
Bagian **Sintesis** di `riset.md`. Temuan lintas tiket diusulkan masuk `docs/design/riset/<topik>.md`.

## Tidak boleh
- Menulis nama, kontak, atau ciri yang mengenali peserta ke repo (situsnya bisa publik).
- Menambah "temuan" yang tidak punya pengamatan pendukung.
