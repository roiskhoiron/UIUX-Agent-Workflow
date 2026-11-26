---
name: frame-problem
description: Merumuskan masalah desain sebuah tiket - siapa penggunanya, tugas yang ingin diselesaikan, dan hambatannya. Bidang riset; dipakai /validate-tiket untuk tiket besar. Use when asked to frame a design problem or write a problem statement; kata kunci - rumuskan masalah, problem statement, jobs to be done.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/validate-tiket` langkah 5 (tiket besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/proses.md` serta `docs/design/kaidah/riset.md` (Jobs to Be Done).

## Masukan
Tiket + AC, dokumen business discovery (memory project → Sumber dokumen), riset lama di `docs/design/riset/`.

## Langkah
1. Tulis rumusan dalam tiga bagian, tiap bagian dengan **sumber dan tingkat bukti**:
   | Bagian | Pertanyaan | Contoh |
   |---|---|---|
   | Pengguna | Siapa, dalam situasi apa? | "Agen lapangan, di jalan, satu tangan" |
   | Tugas | Apa yang ingin mereka selesaikan (bukan fitur apa yang diminta)? | "Mencatat kunjungan sebelum lupa" |
   | Hambatan | Apa yang sekarang menghalangi? | "Form 12 kolom, wajib sinyal" |
2. Rangkai menjadi satu kalimat: "Ketika <situasi>, <pengguna> ingin <tugas>, supaya <hasil>; sekarang terhalang <hambatan>."
3. Bagian tanpa sumber dari pengguna aplikasi ini → tingkat **Hipotesis**, dan masuk "Yang belum diketahui".
4. Rumusan bertentangan dengan AC tiket (tiket meminta solusi untuk masalah lain) → catat sebagai pertanyaan untuk reporter; jangan diam-diam mengubah AC.

## Keluaran
Bagian **Rumusan masalah** di `riset.md` dan ringkasannya di laporan validasi (`report-format.md`).

## Tidak boleh
Mengarang persona atau kutipan pengguna. Persona buatan agen ditulis sebagai Hipotesis, dengan label itu.
