---
name: audit-issue
description: Audit hanya-baca sebuah keluhan atau pertanyaan UI/UX yang belum menjadi tiket - bandingkan aplikasi yang berjalan dengan prototipe dan mockup, nilai dengan heuristik dan aksesibilitas, baca data pemakaian, lalu tulis satu laporan dengan saran tiket. Dipanggil lewat `/audit-issue "<teks>" [--solo|--tim] [lampiran...]`. Use when asked to audit a UI/UX complaint or compare the live app against the design; kata kunci - audit desain, aplikasi beda dengan desain, telusuri keluhan tampilan.
argument-hint: "\"<teks permintaan>\" [--solo|--tim] [lampiran...]"
---
Audit permintaan di `$ARGUMENTS`: teks dalam tanda kutip, flag `--solo`/`--tim` (opsional), lalu path/link lampiran (opsional). Peranmu = **SPV audit**. Audit **hanya-baca**: tidak mengubah repo mana pun, tidak mengubah berkas desain, tidak membuat/mengomentari/memindah tiket. Guard memaksanya untuk repo dan tiket selama mode audit menyala.

Baca dulu (jangan disalin ke sini): `~/.agent-workflow/uiux/skills/_shared/rules.md`, `design.md`, `kaidah.md`, `report-format.md` (→ Laporan audit), dan `~/.agent-workflow/uiux/agents/auditor.md`. Skill khas: `~/.agent-workflow/uiux/skills/{capture-live,compare-design,evaluate-heuristics,check-a11y-live,read-analytics}/SKILL.md`.

```mermaid
flowchart LR
  A[Mode audit on] --> L[Baca lampiran] --> P[Pecah pertanyaan]
  P --> C[Tangkap aplikasi berjalan] --> B[Bandingkan dengan prototipe dan mockup]
  B --> E[Heuristik + aksesibilitas + data pemakaian] --> K[Simpulkan] --> F[Laporan] --> X[Mode audit off]
```

## Langkah
0. **Cek awal:**
   - `AGENT_LOCK_PID=$PPID "$UIUX_WORKFLOW_DIR/bin/audit-mode.sh" on` sebelum apa pun.
   - Slug = `<yyyymmdd-hhmm>-<3 kata pertama permintaan, huruf kecil, spasi → ->`; `mkdir -p "${TMPDIR:-/tmp}/uiux/audit/<slug>"`. **Semua berkas kerja hanya di sana.**
   - Baca semua lampiran (screenshot keluhan, rekaman, dokumen). Gagal dibuka → catat.
1. **`split-questions`:** gejala, platform, layar/state, dan daftar pertanyaan yang bisa dijawab bukti (mis. "apakah aplikasi menyimpang dari prototipe?", "apakah prototipenya sendiri bermasalah?"). Kabur → periksa dulu, lalu tanya dengan satu saran.
   - **Rujukan desain:** cari tiket/prototipe asal layar itu di repo prototipe (`git grep`, `prototypes/*/tiket.json` di `origin/<utama>`; dibaca tanpa checkout). Tidak ada prototipe → audit tetap jalan terhadap mockup dan kaidah; sebut di laporan.
   - **Versi aplikasi:** yang disebut di permintaan; tidak ada → tanya atau pakai versi rilis terbaru, dan catat.
2. **Pilih mode** (`--solo`/`--tim` memaksa; tanpa flag → satu platform dan sempit = solo, selain itu tim).
   - **Solo:** sesi ini menjalankan `auditor.md` sendiri.
   - **Tim:** tiap worker = teammate `auditor` (`rules.md` → Orkestrasi), satu per platform; nama Cecep, Dadang. Teammate otomatis ikut hanya-baca selama mode audit sesi ini aktif. Isi tugas: "Ikuti `~/.agent-workflow/uiux/agents/auditor.md`", slug, pertanyaan yang ditugaskan, versi aplikasi, alamat prototipe, path lampiran.
3. **`capture-live`:** screenshot aplikasi yang berjalan pada layar dan state yang dipersoalkan, seukuran frame platformnya. Aplikasi tidak bisa dijalankan atau state tidak bisa dicapai → pakai screenshot dari lampiran dan tandai sumbernya.
4. **`compare-design`:** aplikasi vs prototipe (`test-states` atas situs terbit, `--base <alamat Pages>`) vs mockup (kunci `design:<berkas>`, hanya membaca/ekspor). Tiap selisih digolongkan dengan tabel toleransi di `design.md` → Sinkron mockup, dan diberi arah: **aplikasi menyimpang**, **prototipe tertinggal**, atau **mockup tertinggal**.
5. **`evaluate-heuristics`** dan **`check-a11y-live`** pada aplikasi yang berjalan (web: `tools/a11y-check.cjs --url`; native: pemeriksaan manual dari screenshot, batasnya ditulis). **`read-analytics`** bila pertanyaan menyangkut perilaku pemakaian dan datanya tersedia.
6. **Simpulkan:** akar masalah + keyakinan (**pasti** / **kuat** / **dugaan**), dampak bagi pengguna, tim yang perlu bertindak (desain / Mobile / Frontend). Klaim tanpa bukti ditulis sebagai dugaan.
7. **`write-report`:** `${TMPDIR:-/tmp}/uiux/audit/<slug>/laporan.md` sesuai `report-format.md` → Laporan audit, dengan saran tiket (tidak dibuat). Platform dokumentasi bukan `repo` → publikasikan di sana; `repo` → serahkan path berkasnya ke user (audit tidak menulis ke repo).
8. **Bersihkan & ringkas:** hentikan semua teammate, lepas kunci, lalu `AGENT_LOCK_PID=$PPID "$UIUX_WORKFLOW_DIR/bin/audit-mode.sh" off` sebagai panggilan shell tersendiri. Di chat: lokasi laporan + satu kalimat kesimpulan.

## Berhenti lebih awal / galat
Sebelum berhenti (tanya, galat, user membatalkan): hentikan semua teammate, lepas semua kunci, tulis bagian laporan yang sudah ada temuannya dan tandai sisanya belum selesai, lalu matikan mode audit.

## Tidak pernah
- Membuat, mengedit, mengomentari, atau memindah tiket.
- Commit, checkout, branch, worktree, PR, edit berkas repo (prototipe maupun aplikasi), atau menulis ke repo lewat shell (guard tidak menangkap `sed -i`/`>`, jadi ini tanggung jawabmu).
- Mengubah berkas desain di platform desain (hanya membaca dan mengekspor).
- Mengisi form, login dengan akun nyata, atau menulis data di aplikasi produksi.
