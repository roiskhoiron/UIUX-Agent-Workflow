---
name: critique-concepts
description: Mengkritik tiap arah konsep terhadap kaidah UI/UX, lalu memberi rekomendasi beserta risikonya untuk diputuskan Lead UI/UX. Bidang evaluasi; dipakai /develop-tiket untuk tiket besar. Use when asked to critique or compare design concepts; kata kunci - kritik konsep, bandingkan arah desain, design critique.
---
**Bidang:** evaluasi · **Peran (tim):** Reviewer (bukan pembuat arah itu) · **Dipakai di:** `/develop-tiket` langkah 3

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/heuristik.md`, `docs/design/kaidah/hukum-ux.md`.

## Masukan
Tiga arah dari `explore-concepts` (mockup + catatan di `konsep.md`), `riset.md`, `rencana.md`.

## Langkah
1. Nilai tiap arah terhadap **ukuran yang sama**, tiap sel dengan alasan singkat:
   | Ukuran | Arah A | Arah B | Arah C |
   |---|---|---|---|
   | Menjawab rumusan masalah dan AC | | | |
   | Heuristik Nielsen yang terpenuhi / terlanggar | | | |
   | Hukum persepsi dan interaksi (Jakob, Hick, Fitts, Tesler) | | | |
   | Risiko aksesibilitas | | | |
   | Kecocokan dengan pedoman platform | | | |
   | Biaya: token/komponen baru, layar, kerja developer | | | |
   | Dukungan bukti (Kuat / Sedang / Lemah / Hipotesis) | | | |
2. Untuk tiap kaidah yang **dilanggar**: benarkah imbalan yang diklaim sepadan? Imbalan tanpa bukti ditulis sebagai Hipotesis dan masuk "yang perlu diuji".
3. Cari juga yang **tidak disebut** pembuatnya: kaidah yang terlanggar tanpa disadari, state yang sulit di arah itu (galat, kosong, offline).
4. Tulis **rekomendasi**: satu arah (atau gabungan yang disebut jelas), alasan utama, **risiko terbesar**, dan apa yang harus diuji lebih dulu. Arah A adalah pembanding: arah lain direkomendasikan hanya bila unggulnya bisa dijelaskan.
5. Tulis ke `konsep.md` (bagian Kritik dan Rekomendasi). Penilaian agen berstatus **Hipotesis**; sebut begitu.

## Keluaran
`konsep.md` lengkap sampai Rekomendasi. Bagian **Keputusan Lead UI/UX** dibiarkan kosong untuk manusia.

## Tidak boleh
Memilih arah atas nama Lead UI/UX. Menilai dengan selera ("lebih modern", "lebih bersih") tanpa kaidah. Mengkritik arah yang dibuat sendiri tanpa mencatat bahwa kritiknya tidak independen.
