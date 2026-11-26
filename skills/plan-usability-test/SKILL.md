---
name: plan-usability-test
description: Menyusun rencana uji kegunaan untuk dijalankan manusia - skenario tugas, kriteria berhasil, dan kuesioner System Usability Scale - atas prototipe sebuah tiket. Bidang riset; dipakai /rilis-tiket. Use when asked to prepare a usability test; kata kunci - uji kegunaan, usability test, skenario tugas, SUS.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/rilis-tiket` langkah 3d

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/riset.md` (uji kegunaan, SUS).

## Masukan
Alamat prototipe (pratinjau atau tetap), AC tiket, `rencana.md` (alur pengguna), daftar "Yang perlu diuji".

## Langkah
1. Tidak ada akses ke pengguna (memory project → Akses pengguna) → lapor ke user dan selesai.
2. **Tujuan uji**: keputusan desain mana yang diuji (ambil dari "Yang perlu diuji": keputusan berbukti Lemah/Hipotesis).
3. **Skenario tugas** (3–6): ditulis sebagai tujuan pengguna, bukan petunjuk langkah. Tidak menyebut label tombol.
   | # | Skenario | Alamat mulai | Berhasil bila | Batas waktu |
   |---|---|---|---|---|
   | 1 | "Anda ingin masuk ke akun Anda." | `…/masuk.html?state=kosong` | sampai di state `berhasil` tanpa bantuan | 2 menit |
   Alamat mulai memakai alamat state, supaya tiap peserta mulai dari keadaan yang sama.
4. **Ukuran per tugas**: berhasil / berhasil dengan bantuan / gagal, waktu, salah langkah, kutipan.
5. **Kuesioner SUS** setelah semua tugas: ambil sepuluh pernyataan baku dan cara menghitung dari sumber di `riset.md`; jangan menulis ulang dari ingatan.
6. **Naskah moderator**: pembuka (yang diuji desainnya, bukan peserta), minta berpikir keras, tidak membantu kecuali peserta menyerah.
7. Catat batas prototipe yang perlu diketahui moderator (data rekaan, bagian yang belum hidup).

## Keluaran
`docs/tickets/<KODE>/uji-kegunaan-rencana.md` (lewat branch tiket atau `docs/<KODE>`). Lalu **berhenti**: manusia yang menjalankan uji. Hasilnya diolah `synthesize-research`.

## Tidak boleh
Menjalankan "uji" dengan agen sebagai peserta dan melaporkannya sebagai hasil. Cognitive walkthrough oleh agen ada di skill `walkthrough-cognitive`, dan statusnya Hipotesis.
