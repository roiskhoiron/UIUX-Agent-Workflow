---
name: walkthrough-cognitive
description: Menelusuri tugas langkah demi langkah di prototipe dari sudut pandang pengguna baru (cognitive walkthrough), dengan empat pertanyaan tiap langkah; hasilnya berstatus hipotesis. Bidang evaluasi; dipakai /develop-tiket untuk tiket besar. Use when asked for a cognitive walkthrough; kata kunci - cognitive walkthrough, telusur tugas, pengguna baru.
---
**Bidang:** evaluasi · **Peran (tim):** QA · **Dipakai di:** `/develop-tiket` langkah 7 (tiket besar)

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md`, `~/.agent-workflow/uiux/skills/_shared/kaidah.md` (→ "Agen tidak berpura-pura menjadi pengguna"), dan di repo prototipe `docs/design/kaidah/heuristik.md`.

Cognitive walkthrough adalah telaah oleh penilai, **bukan** uji dengan pengguna. Hasilnya Hipotesis, dan menjadi bahan `plan-usability-test`.

## Masukan
Rumusan pengguna dan tugas (`riset.md`), alur di `rencana.md`, alamat prototipe.

## Langkah
1. Tetapkan **siapa** (pengguna baru: apa yang ia tahu dan tidak tahu, dari riset; tanpa riset → tulis asumsinya) dan **2–4 tugas** dari AC.
2. Untuk tiap tugas, tulis urutan tindakan yang benar, lalu jalani di prototipe mulai dari alamat state awal. Di **tiap langkah** jawab empat pertanyaan:
   | # | Pertanyaan | Gagal bila |
   |---|---|---|
   | 1 | Apakah pengguna akan mencoba mencapai hasil langkah ini? | tujuan langkah tidak jelas dari layar |
   | 2 | Apakah ia melihat bahwa tindakan yang benar tersedia? | kontrol tersembunyi, di luar layar, atau tidak tampak bisa ditekan |
   | 3 | Apakah ia mengaitkan tindakan itu dengan hasil yang diinginkan? | label atau ikon tidak cocok dengan kata pengguna |
   | 4 | Setelah bertindak, apakah ia melihat kemajuan? | tidak ada umpan balik, atau umpan balik menyesatkan |
3. Catat tiap jawaban "tidak" atau "belum tentu":
   | Tugas | Langkah (`layar?state`) | Pertanyaan | Mengapa bisa gagal | Saran | Keparahan |
   |---|---|---|---|---|---|
   Kaitkan dengan heuristik atau hukum yang relevan bila ada.
4. Jalani juga satu **jalur gagal** per tugas (salah isi, tanpa jaringan): apakah pengguna bisa pulih?
5. Semua temuan berlabel **Hipotesis**. Yang keparahannya 3–4 diperbaiki; sisanya masuk "Yang perlu diuji" di `rencana.md`.

## Keluaran
Bagian **Cognitive walkthrough** di `desain.md`.

## Tidak boleh
Menulis hasil sebagai "pengguna kesulitan…" seolah-olah diamati. Bentuk yang benar: "pengguna baru mungkin…".
