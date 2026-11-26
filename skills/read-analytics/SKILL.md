---
name: read-analytics
description: Membaca data pemakaian yang disediakan untuk sebuah tiket atau audit - corong, titik putus, dan layar yang jarang dibuka - lalu menuliskannya sebagai temuan bertingkat bukti. Bidang riset; dipakai /validate-tiket (tiket besar) dan /audit-issue. Use when asked to read usage analytics for a design decision; kata kunci - data pemakaian, corong, titik putus, analytics.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher / Auditor · **Dipakai di:** `/validate-tiket` langkah 5 (tiket besar), `/audit-issue` langkah 5

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/riset.md` (HEART).

## Masukan
Kunci **Data pemakaian** di memory project: alat, cara akses, atau "tidak ada". Belum tercatat → tanya user sekali (alat apa, lewat konektor atau ekspor berkas), simpan.

## Langkah
1. Data **tidak tersedia** → tulis "tidak ada data pemakaian" di `riset.md` dan selesai. Jangan memperkirakan angka.
2. Tersedia → ambil hanya yang menyangkut layar/alur tiket, **hanya-baca**, data teragregasi:
   | Yang dicari | Pertanyaan |
   |---|---|
   | Corong | Dari langkah pertama alur, berapa yang sampai selesai? |
   | Titik putus | Di langkah mana paling banyak berhenti? |
   | Layar jarang dibuka | Layar/fitur mana yang hampir tidak dipakai? |
   | Galat | State gagal mana yang paling sering muncul? |
3. Tiap angka ditulis dengan: sumber (nama laporan/kueri), rentang tanggal, ukuran sampel, dan definisinya. Tanpa keempatnya, angka tidak dipakai.
4. Tingkat bukti **Kuat** (data pengguna aplikasi ini), kecuali sampel kecil atau definisi tidak jelas: sebut batasnya dan turunkan ke **Lemah**.
5. Data menjawab *apa* yang terjadi, bukan *mengapa*: dugaan sebab ditulis sebagai **Hipotesis** dan diusulkan untuk wawancara (`plan-interview`).

## Keluaran
Bagian **Data pemakaian** di `riset.md` (atau di laporan audit).

## Tidak boleh
Mengekspor atau menulis data perorangan (nama, email, ID pengguna) ke dokumen, tiket, atau repo. Mengubah konfigurasi alat analitik.
