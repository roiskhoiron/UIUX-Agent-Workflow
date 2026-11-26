---
name: validate-tiket
description: Validasi tiket desain UI/UX sebelum dikerjakan - kebutuhan jelas, mockup atau rujukan tersedia, token dan komponen mencukupi, ukuran tiket dan riset secukupnya; solo atau tim (UX Researcher, Information Architect, PjM). Dipanggil lewat `/validate-tiket KODE... [--solo|--tim]`. Use when asked to validate or check feasibility of a design ticket; kata kunci - validasi tiket desain, cek tiket UI/UX, layak dikerjakan.
argument-hint: KODE-TIKET... [--solo|--tim]
---
Validasi satu atau lebih tiket desain (`$ARGUMENTS`). Peranmu = **Validator**; di mode tim kamu juga **SPV** (orchestrator). Tidak menulis prototipe, tidak memindah tiket ke Done.

Baca dulu (jangan disalin ke sini): `~/.agent-workflow/uiux/skills/_shared/rules.md`, `design.md`, `kaidah.md`, `skillset.md`, `report-format.md`, dan `~/.agent-workflow/uiux/agents/validator.md`; mode tim juga `~/.agent-workflow/uiux/agents/{ux-researcher,information-architect,pjm}.md`. Skill khas dibaca saat sampai di langkahnya: `~/.agent-workflow/uiux/skills/<nama>/SKILL.md`. Skrip: `$UIUX_WORKFLOW_DIR/bin/<skrip>` (`UIUX_WORKFLOW_DIR` diisi seperti di `rules.md`).

**Mode:** sesi ini bertindak langsung sebagai Validator/SPV. Tiket berurutan.
- `--solo` (atau tanpa flag untuk tiket kecil/sedang): sesi ini mengerjakan semua langkah sendiri.
- `--tim` (tanpa flag: tiket besar): langkah 5–6 dibagi ke teammate, lihat "Mode tim".

```mermaid
flowchart LR
  P[Prasyarat: papan, dokumen, desain] --> B[Baca tiket + sinkron dokumen] --> U[Ukuran tiket]
  U --> R[Riset sesuai ukuran] --> I[Layar terdampak + kecukupan sistem desain]
  I --> T[Tiket terkait] --> L[Laporan validasi] --> K[Komentar tiket] --> G{Layak?}
  G -- ya --> N[In Progress]
  G -- tidak --> O[Tetap Todo]
```

## Langkah
1. **Prasyarat (sekali, sebelum tiket pertama):**
   - `setup-board`: checklist **Platform tiket** di `rules.md` lulus (belum ada di memory project → berhenti dan tanya); daftar status project ada (belum → "Setup status tiket"; tanpa platform → lewati); adapter terjangkau.
   - `setup-docs`: **Platform dokumentasi** tercatat (`rules.md`); belum → tanya sekali, tanpa jawaban lain `repo`.
   - `setup-design` (skill): platform desain, lokasi berkas desain, platform target, ukuran frame, repo prototipe (+ status situs publik/privat), dan Lead UI/UX tercatat; repo prototipe punya kerangka.
   - `sync-docs` (sekali per sesi): `git -C <checkout repo prototipe> fetch origin`; baca `tokens/`, `docs/komponen.html`, dan `docs/design/` dari `origin/<utama>` tanpa checkout. Sumber dokumen lain (business discovery, API contract, riset lama) dari memory project: repo terpisah → `git pull` di checkout dokumen itu. Catat ref yang dibaca.
2. **Per tiket, berurutan.** Ulangi 3–9 untuk tiap KODE; satu laporan per tiket.
3. **`read-ticket`:** baca tiket, komentar, lampiran, dan tautan lewat adapter platform. Catat AC, platform target yang disebut, dan tautan mockup/rujukan.
   **Deteksi jejak** (tiap tiket): folder `prototypes/<KODE>/` di `origin/<utama>` atau di branch `origin/*/<KODE>`, dan PR `gh pr list --state all --search <KODE>` / `glab mr list --all --search <KODE>`. Ada → **validasi ulang**: baca penolakan sejak putaran terakhir (komentar arahan di tiket + komentar review PR dari manusia), lalu golongkan tiap poin:
   | Golongan | Tindakan |
   |---|---|
   | **Desain meleset** (kebutuhan tetap) | Keputusan **Layak**; daftar revisi masuk "Yang ditolak" |
   | **Kebutuhan berubah/kurang** | Cek ulang terhadap dokumen dan mockup terbaru; tidak jelas → tanya user; keputusan memakai tabel "Aturan keputusan" |
   Jejak ada tapi tidak ada komentar penolakan → tanya user apa yang ditolak.
4. **`size-design`** (skill): tentukan ukuran **Kecil / Sedang / Besar** dan daftar skill yang dijalankan dan dilewati (tabel di `skillset.md`). Ragu → pilih ukuran lebih kecil dan sebut alasannya; naik ukuran bila ternyata menyentuh navigasi atau butuh komponen baru.
5. **Riset sesuai ukuran** (skill; hasil ke `riset.md`, tiap temuan dengan tingkat bukti):
   | Ukuran | Skill |
   |---|---|
   | Kecil | tidak ada |
   | Sedang | `benchmark-patterns` |
   | Besar | `frame-problem` → `review-literature` → `benchmark-patterns` → `read-analytics` → `plan-interview` → `synthesize-research` |
   Riset yang butuh manusia (wawancara) → agen menyiapkan panduannya dan mencatat "menunggu hasil"; **tidak** mensimulasikan jawaban pengguna. Data pemakaian tidak tersedia → tulis "tidak ada data", jangan mengarang angka.
6. **`inventory-screens`** lalu **`check-design-system`** (skill): daftar layar dan komponen terdampak beserta state yang dibutuhkan; kecukupan token dan komponen. Token/komponen yang **kurang** → masuk laporan sebagai pertanyaan "berhenti dan tanya"; validasi tidak membuatnya.
   **Bahan desain:** tiket sedang/besar tanpa mockup maupun rujukan → paling tinggi **Layak dengan catatan** bila mockup memang bagian dari tiket ini (dibuat di `/develop-tiket`), **Tidak layak** bila tiket mengandaikan mockup sudah ada.
7. **`find-related`:** selain tautan yang ada, cari tiket Todo/In Progress dan PR terbuka yang menyentuh layar, token, atau komponen yang sama; mode tim dikerjakan PjM. Catat juga tiket Mobile/Frontend yang **diblokir** tiket desain ini (`design.md` → Posisi terhadap Product Designer). Tautan antar-tiket tidak dibuat sendiri: cukup disarankan di komentar.
   **Aturan keputusan:**
   | Kondisi | Keputusan | Tindakan |
   |---|---|---|
   | AC jelas, bahan desain ada atau memang dibuat di tiket ini, sistem desain cukup | Layak | lanjut |
   | Informasi minim, AC inti jelas; atau ada token/komponen kurang | Layak dengan catatan | Pertanyaan di komentar tiket |
   | AC inti kabur, atau tujuan bisa ditafsirkan lebih dari satu cara | Tidak layak | Tetap Todo; komentar berisi daftar yang harus dilengkapi |
   | Bertabrakan dengan tiket/dokumen lain | Tidak layak sampai diputuskan | Komentar menyebut kedua tiket + titik tabrakan; tanya user mana yang berlaku |
   | Tumpang tindih tapi selaras | Layak dengan catatan | Saran urutan pengerjaan |
8. **`write-report`:** laporan validasi sesuai `report-format.md`.
   - Platform dokumentasi `repo`: buat worktree + branch tiket (`rules.md` → Workspace & worktree; branch `<jenis>/<KODE>` dari `origin/<utama>`; sudah ada → pakai), tulis `docs/tickets/<KODE>/validasi.md` (+ `riset.md`), commit `docs: <KODE> laporan validasi`, `git push -u origin <branch>`. Tautan laporan = alamat berkas di branch itu. `/develop-tiket` melanjutkan di worktree yang sama.
   - Platform lain: tulis di sana; simpan tautannya.
   Berkas kerja sementara hanya di `${TMPDIR:-/tmp}/uiux/<KODE>/`.
9. **`post-decision`:** komentar tiket (baris pertama = tautan laporan, lalu keputusan + alasan singkat + pertanyaan bila ada). Layak / Layak dengan catatan → pindah status ke **In Progress**. Tidak layak → tetap Todo. Lepas semua kunci.
10. **Mode tim** (menggantikan langkah 5–7; SPV tetap menulis laporan, komentar, transisi):
    | Peran | Model | Skill yang dipegang |
    |---|---|---|
    | UX Researcher | `claude-opus-5-5` | skill riset langkah 5 |
    | Information Architect | `claude-sonnet-5-5` | `inventory-screens`, `check-design-system` |
    | PjM | `claude-sonnet-5-5` | `find-related` |
    Brief: KODE, ringkasan tiket + AC, ukuran tiket, lokasi dokumen + ref, checkout repo prototipe (hanya-baca), folder `${TMPDIR:-/tmp}/uiux/<KODE>/`. Prompt: "Ikuti `~/.agent-workflow/uiux/agents/<peran>.md`". Gabungkan semua `${TMPDIR:-/tmp}/uiux/<KODE>/*.md` jadi satu laporan. Hentikan teammate yang tugasnya habis.
11. **Ringkasan akhir** (setelah semua tiket):

    | KODE | Ukuran | Keputusan | Tautan laporan |
    |---|---|---|---|

## Berhenti lebih awal / galat
Sebelum berhenti (guard, tanya, galat, user membatalkan): lepas semua kunci, hentikan teammate, dan laporkan posisi terakhir per tiket. Pertanyaan wajib (`rules.md` → Selalu berhenti dan tanya): tanya di chat dengan ringkasan + satu saran.
