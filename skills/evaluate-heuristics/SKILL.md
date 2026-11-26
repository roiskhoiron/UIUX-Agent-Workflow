---
name: evaluate-heuristics
description: Menilai layar (prototipe tiap state, atau aplikasi yang berjalan) dengan sepuluh heuristik Nielsen dan memberi tingkat keparahan tiap temuan. Bidang evaluasi; dipakai /develop-tiket dan /audit-issue. Use when asked for a heuristic evaluation; kata kunci - evaluasi heuristik, heuristik Nielsen, tingkat keparahan.
---
**Bidang:** evaluasi · **Peran (tim):** QA / Auditor · **Dipakai di:** `/develop-tiket` langkah 7 (tiket sedang dan besar), `/audit-issue` langkah 5

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md`, dan di repo prototipe `docs/design/kaidah/heuristik.md` (sepuluh heuristik, skala keparahan 0–4, format temuan).

## Masukan
Alamat tiap state (prototipe) atau screenshot (aplikasi), alur pengguna di `rencana.md`, AC.

## Langkah
1. **Dua putaran.** Putaran pertama: jalani alur dari awal sampai akhir seperti pengguna, tanpa mencatat. Putaran kedua: per layar × state, periksa terhadap H1–H10 dengan pertanyaan di `heuristik.md`.
2. Perhatikan khusus state yang sering terlupa: `memuat` (H1), `gagal` dan `offline` (H9, H3), `kosong` (H6, H10), dan perpindahan antarlayar (H4).
3. Tiap temuan satu baris:
   | Lokasi | Heuristik | Keparahan | Apa yang terlihat | Saran | Tingkat bukti |
   |---|---|---|---|---|---|
   | `masuk?state=gagal` | H9 | 3 | Pesan tidak menyebut langkah berikutnya | Tambah "Periksa lagi…, lalu coba kembali" | Hipotesis |
   Keparahan dari tiga hal: seberapa sering, seberapa besar dampaknya, bisakah pengguna melewatinya sendiri.
4. Penilaian agen berstatus **Hipotesis**, kecuali didukung temuan riset atau data pemakaian (sebut sumbernya, tingkatnya naik).
5. Satu masalah yang melanggar beberapa heuristik ditulis sekali, dengan heuristik utamanya. Selera visual tanpa heuristik bukan temuan.
6. Keparahan **3 dan 4 = wajib** diperbaiki sebelum Ready To Review; 1 dan 2 = saran.
7. Catat juga 2–3 hal yang **sudah baik** beserta heuristiknya, supaya tidak hilang di revisi.

## Keluaran
Bagian **Heuristik** di `desain.md` (atau laporan audit): tabel temuan terurut dari keparahan tertinggi.

## Tidak boleh
Memperbaiki prototipe sendiri saat mengevaluasi (temuan kembali ke Prototyper). Menulis jumlah temuan sebagai "skor kegunaan".
