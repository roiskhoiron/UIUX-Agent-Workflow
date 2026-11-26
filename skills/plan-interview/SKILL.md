---
name: plan-interview
description: Menyusun panduan wawancara pengguna tanpa pertanyaan yang mengarahkan, untuk dijalankan manusia. Bidang riset; dipakai /validate-tiket untuk tiket besar. Use when asked to prepare a user interview guide; kata kunci - panduan wawancara, pertanyaan wawancara pengguna.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/validate-tiket` langkah 5 (tiket besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md` (→ aturan "Riset dengan manusia dikerjakan manusia"), dan di repo prototipe `docs/design/kaidah/riset.md`.

## Masukan
Rumusan masalah dan daftar "Yang belum diketahui" dari `riset.md`; kunci **Akses pengguna** di memory project (belum tercatat → tanya user sekali: ada akses atau tidak, lewat siapa).

## Langkah
1. Tidak ada akses ke pengguna → tulis itu di `riset.md` sebagai batas riset, dan selesai. Jangan mengganti wawancara dengan simulasi.
2. Tulis **tujuan wawancara** (2–3 hal yang ingin diketahui) dan **kriteria peserta** (siapa, berapa orang; 5 orang per kelompok pengguna cukup sebagai awal).
3. Susun panduan 30–45 menit:
   | Bagian | Isi |
   |---|---|
   | Pembuka | perkenalan, izin merekam, tidak ada jawaban salah |
   | Konteks | pekerjaan dan kebiasaan peserta |
   | Cerita terakhir | "Ceritakan terakhir kali Anda <tugas>." Minta urutan kejadian nyata |
   | Gali | "Lalu apa yang terjadi?", "Apa yang menyulitkan?" |
   | Penutup | hal yang belum ditanyakan |
4. Periksa tiap pertanyaan dengan tabel "yang dihindari" di `riset.md`: tidak mengarahkan, tidak hipotetis ("apakah Anda akan…"), tidak ganda. Tidak memperlihatkan desain di sesi wawancara penggalian.
5. Sertakan lembar catatan: kutipan langsung, pengamatan, dan tafsir **dipisah**.

## Keluaran
`docs/tickets/<KODE>/wawancara-panduan.md` + baris "menunggu hasil wawancara" di `riset.md`. Setelah manusia menjalankannya, catatan diolah `synthesize-research`.

## Tidak boleh
Mensimulasikan jawaban peserta, atau menulis "hasil wawancara" tanpa transkrip/catatan dari manusia.
