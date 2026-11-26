---
name: define-metrics
description: Menetapkan ukuran keberhasilan desain sebuah tiket memakai kerangka HEART (Happiness, Engagement, Adoption, Retention, Task success) dengan rantai tujuan, sinyal, dan metrik. Bidang riset; dipakai /rilis-tiket. Use when asked to define design success metrics; kata kunci - metrik desain, HEART, ukuran keberhasilan.
---
**Bidang:** riset dan literatur · **Peran (tim):** UX Researcher · **Dipakai di:** `/rilis-tiket` langkah 3a (tiket sedang dan besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/riset.md` (HEART, dengan tautan sumbernya).

## Masukan
Rumusan masalah dan AC tiket, `rencana.md`, kunci **Data pemakaian** di memory project.

## Langkah
1. Pilih **1–3 dimensi HEART** yang benar-benar menyangkut tiket; tidak semua harus diisi. Perbaikan form biasanya Task success; fitur baru biasanya Adoption.
2. Untuk tiap dimensi, tulis rantai **tujuan → sinyal → metrik**:
   | Dimensi | Tujuan | Sinyal (perilaku yang terlihat) | Metrik (angka yang dihitung) | Sumber data |
   |---|---|---|---|---|
   | Task success | Pengguna bisa masuk tanpa bantuan | sampai di beranda setelah form masuk | % percobaan masuk yang berhasil; waktu median | `<alat analitik>` |
3. Tiap metrik punya: definisi yang bisa dihitung, **nilai awal** (dari `read-analytics`; tidak ada → "belum diukur"), dan kapan dibaca ulang setelah rilis.
4. Target angka **tidak ditetapkan agen**: usulkan, lalu minta Lead UI/UX atau pemilik produk memutuskan.
5. Sinyal yang belum direkam aplikasi → tulis sebagai kebutuhan pelacakan untuk tim Mobile/Frontend (saran tiket, tidak dibuat).

## Keluaran
`docs/tickets/<KODE>/metrik.md`, lewat PR `docs/<KODE>`.

## Tidak boleh
Mengarang nilai awal atau target. Menjanjikan dampak ("akan naik 20%") tanpa dasar.
