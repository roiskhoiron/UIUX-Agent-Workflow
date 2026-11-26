---
name: review-literature
description: Mencari studi dan pedoman yang relevan untuk sebuah tiket desain, lalu merangkumnya dengan tautan sumber dan tingkat bukti. Bidang riset; dipakai /validate-tiket untuk tiket besar. Use when asked for a literature review or design evidence; kata kunci - tinjauan literatur, cari studi, rujukan desain.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/validate-tiket` langkah 5 (tiket besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md` (→ Literasi dan tingkat bukti), dan di repo prototipe `docs/design/kaidah/riset.md`.

## Langkah
1. Dari rumusan masalah (`frame-problem`), tulis 2–4 pertanyaan yang bisa dijawab literatur (mis. "berapa langkah form yang masih wajar di ponsel?").
2. Cari dulu di yang sudah dimiliki: `docs/design/kaidah/` dan `docs/design/riset/` di repo prototipe. Baru kemudian sumber luar, dengan urutan: pedoman platform resmi, standar (W3C, ISO), lembaga riset kegunaan, makalah yang terbit.
3. **Buka sumbernya** sebelum mengutip. Tiap temuan satu baris:
   | Temuan | Sumber (tautan) | Tingkat bukti | Akibat untuk desain |
   |---|---|---|---|
   Studi terbit dan pedoman resmi = **Sedang**; artikel praktik dan pola produk lain = **Lemah**.
4. Sumber tidak bisa dibuka di sesi ini (tanpa akses web, berbayar) → tulis "belum diperiksa" dan jangan pakai isinya sebagai dasar keputusan.
5. Temuan yang saling bertentangan ditulis dua-duanya; jangan memilih yang cocok dengan arah yang disukai.

## Keluaran
Bagian **Literatur** di `riset.md`. Temuan yang berlaku lintas tiket diusulkan masuk `docs/design/riset/` (lewat PR tiket ini).

## Tidak boleh
- **Mengarang** judul studi, penulis, tahun, angka, atau tautan. Tidak yakin → tulis sebagai pendapat agen, tanpa atribusi.
- Menyebut literatur sebagai bukti tentang pengguna aplikasi ini: tingkatnya paling tinggi Sedang.
