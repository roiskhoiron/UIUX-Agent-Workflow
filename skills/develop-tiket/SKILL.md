---
name: develop-tiket
description: Kerjakan tiket desain UI/UX In Progress sampai Ready To Review - rencana desain, arah konsep (tiket besar), mockup di platform desain, token, prototipe HTML/CSS/vanilla JS dengan alamat per state, sinkron mockup, evaluasi, halaman handover, pratinjau, PR. Dipanggil lewat `/develop-tiket KODE... [--solo|--tim] [--batch]`. Use when asked to design, prototype, or build a UI/UX ticket; kata kunci - kerjakan tiket desain, buat prototipe, ubah mockup jadi prototipe.
argument-hint: KODE-TIKET... [--solo|--tim] [--batch]
---
Kerjakan satu atau lebih tiket desain (`$ARGUMENTS`). Sesi ini = **SPV**: ikuti `~/.agent-workflow/uiux/agents/spv.md` (tidak menyetujui visual, tidak memindah ke Done).

Baca dulu (jangan disalin ke sini): `~/.agent-workflow/uiux/skills/_shared/rules.md`, `design.md`, `kaidah.md`, `skillset.md`, `report-format.md`, serta `~/.agent-workflow/uiux/agents/{planner,information-architect,desainer-visual,prototyper,penulis-ux,qa,reviewer,release}.md`. Skill khas dibaca saat sampai di langkahnya: `~/.agent-workflow/uiux/skills/<nama>/SKILL.md`. Skrip workflow: `$UIUX_WORKFLOW_DIR/bin/<skrip>`; alat prototipe: `tools/<alat>` di worktree tiket. Setiap panggilan `design-lock.sh`/`preview-port.sh` diawali `AGENT_LOCK_PID=$PPID` di panggilan shell yang sama.

**Alur:**
- Tiap tiket punya worktree, branch, prototipe, dan PR sendiri. Tiket berbeda jalan paralel.
- `--batch`: beberapa tiket direncanakan bersama (satu putaran pertanyaan ke user, satu ringkasan), tetapi tetap satu PR per tiket, karena pratinjau terbit per branch tiket.
- Mockup dibuat lebih dulu, lalu diubah menjadi prototipe, dan keduanya disinkronkan sebelum review. **Tiket kecil boleh dibalik**: ubah prototipe dulu, lalu mockup disinkronkan.

```mermaid
flowchart TD
  A["1 Sinkron dokumen, baca tiket, gerbang validasi"] --> B["2 Worktree; perjalanan pengguna, struktur, alur"]
  B --> C{"Tiket besar?"}
  C -- "Ya" --> D["3 Tiga arah konsep dan kritik"]
  D --> E(["Lead UI/UX memilih arah"])
  E --> F["4 Mockup di platform desain"]
  C -- "Tidak" --> F
  F --> G["5 Token dan kerangka prototipe"]
  G --> H["6 Komponen, layar, state, interaksi"]
  H --> I["7 Sinkron dengan mockup dan uji tiap state"]
  I --> J["8 Review diff dan screenshot"]
  J -- "revisi" --> H
  J --> K["9 Halaman dokumentasi, pratinjau, PR"]
  K --> L["10 Komentar tiket"]
  L --> M["11 Ready To Review"]
```

| # | Langkah | Siapa (tim) | Skill | Hasil |
|---|---|---|---|---|
| 1 | Sinkron dokumen, baca tiket, laporan validasi, hasil riset | SPV | `gate-validation` | Gerbang validasi lolos dan Acuan tiket |
| 2 | Worktree dan branch; perjalanan pengguna, struktur, alur | Planner / Information Architect | `setup-worktree`, `map-journey`, `structure-ia`, `write-flow` | `rencana.md`, Draft PR |
| 3 | Tiket besar: tiga arah konsep, kritik, manusia memilih | Desainer visual, Reviewer | `explore-concepts`, `critique-concepts` | `konsep.md` dengan arah terpilih |
| 4 | Mockup tiap layar dan state | Desainer visual | `build-mockup` | Mockup per layar dan state |
| 5 | Token, folder prototipe, frame | Prototyper | `build-tokens`, `scaffold-prototype` | `tokens.css` dan kerangka |
| 6 | Komponen, layar, state, interaksi, teks, gerak | Prototyper, Penulis UX | `build-components`, `build-screens`, `wire-states`, `wire-interactions`, `write-microcopy`, `design-motion` | Prototipe dengan alamat per state |
| 7 | Bandingkan mockup, uji state, aksesibilitas, lint, heuristik | QA | `sync-mockup`, `test-states`, `check-a11y-live`, `lint-tokens`, `evaluate-heuristics`, `walkthrough-cognitive` | `desain.md` dengan kaidah per temuan |
| 8 | Review diff dan screenshot terhadap AC | Reviewer | `review-code` | Lolos atau daftar revisi |
| 9 | Halaman handover, pratinjau, PR siap review | Release | `write-docs-page`, `deploy-preview`, `open-pr` | Tautan pratinjau dan PR |
| 10 | Rangkum tautan di komentar tiket | Release | `post-summary` | Komentar tiket |
| 11 | Geser tiket | Release | `move-ticket` | Ready To Review |

## Langkah
1. **Prasyarat, baca tiket, gerbang validasi.**
   - Prasyarat sama dengan `/validate-tiket` langkah 1 (`setup-board`, `setup-docs`, `setup-design`, `sync-docs`); daftar status project punya **Ready To Review**.
   - **Baca tiket** + komentar + tiket terkait/blocking (adapter platform). Tiket blocking belum selesai / kebutuhan kabur → periksa dulu, lalu tanya.
   - **Jejak pengerjaan sebelumnya** (tiket kembali ke Todo): ada `prototypes/<KODE>/` atau PR → **wajib baca** komentar review manusia (PR + tiket) sejak putaran terakhir. Hasilnya daftar **Yang ditolak** (masuk `rencana.md`, tiap poin jadi tugas). Tidak ada komentar penolakan → tanya user apa yang ditolak. PR sudah **merged** → branch baru `<jenis>/<KODE>` tidak bisa dipakai ulang: pakai `fix/<KODE>` dari `origin/<utama>` dan Draft PR baru yang menyebut PR lama.
   - **`gate-validation`:** cari laporan validasi terbaru (`docs/tickets/<KODE>/validasi.md` di branch tiket, atau tautan di komentar tiket) dan **baca**.
     | Kondisi | Tindakan |
     |---|---|
     | Belum pernah divalidasi | Tanya user: jalankan `/validate-tiket` dulu, atau lanjut dengan cek singkat SPV (ukuran tiket + kecukupan sistem desain; dicatat di rencana) |
     | **Tidak layak** | Berhenti dan tanya |
     | **Layak dengan catatan** | Tiap catatan masuk rencana sebagai tugas atau pertanyaan; token/komponen yang kurang → **tanya user sekarang**, sebelum langkah 5 |
     | **Layak** | Lanjut |
   - Dokumen berubah sejak validasi (bandingkan ref) dan menyentuh AC atau mockup → sebut perbedaannya dan tanya user sebelum lanjut.
   - Hasilnya **Acuan tiket**: tautan + ref laporan validasi, `riset.md`, mockup/rujukan, API contract (untuk data contoh), ukuran tiket, platform target dan ukuran frame. Acuan masuk rencana dan semua brief.
2. **Mode, worktree, rencana desain, Draft PR.**
   - **Mode:** `--solo`/`--tim` memaksa; tanpa flag → tiket kecil = solo, selain itu tim.
   - **`setup-worktree`:** worktree tiket `<repo>-<nomor>` + branch (`rules.md` → Workspace & worktree); dibuat `/validate-tiket` → pakai. Kunci `checkout:<path>`.
   - **Strategi dan struktur** sesuai ukuran (`skillset.md`): besar → `map-journey`, `structure-ia`, `write-flow`; sedang → `write-flow` (+ dua lainnya bila navigasi berubah); kecil → dilewati.
   - **`rencana.md`** sesuai `report-format.md`. Tim: SPV memanggil **Planner** (kerangka rencana + pembagian tugas) dan **Information Architect** (isi strategi dan struktur); solo/tiket kecil: SPV menulis sendiri. Commit `docs: <KODE> rencana desain`.
   - **Situs publik?** Baca status situs di memory project. Publik dan tiket memuat desain yang belum dirilis → **berhenti dan tanya** sebelum Draft PR dibuka (begitu PR ada, pratinjau terbit).
   - **`open-pr` (Draft), oleh Release:** `git push -u origin <branch>`, lalu `gh pr create --draft` / `glab mr create --draft` ke `<utama>`. Isi: tautan rencana, Acuan tiket, alamat pratinjau `preview/<KODE>/`. Tiket dengan jejak: PR yang ada dikembalikan ke Draft, bukan Draft baru.
3. **Arah konsep (hanya tiket besar; sedang bila diminta).**
   - **`explore-concepts`** (Desainer visual): tiga arah, A konvensional, B perbaikan, C berani, sebagai mockup kasar layar kunci di platform desain (kunci `design:<berkas>`).
   - **`critique-concepts`** (Reviewer; solo: sesi ini, dicatat bukan independen): kritik tiap arah terhadap kaidah, rekomendasi + risiko. Tulis `konsep.md`.
   - **Berhenti dan tanya Lead UI/UX**: kirim tabel perbandingan + tautan mockup + rekomendasi. Arah terpilih, pemilih, tanggal, dan alasan dicatat di `konsep.md`. **Tanpa pilihan manusia, tidak lanjut ke langkah 4.**
4. **`build-mockup`** (Desainer visual): mockup tiap layar **dan tiap state** di platform desain, memakai variabel yang disinkronkan dari `tokens/`. Ekspor PNG 1x seukuran frame ke `${TMPDIR:-/tmp}/uiux/<KODE>/mockup/<layar>--<state>.png`. Platform desain tidak terjangkau → berhenti dan tanya (`design.md` → Platform desain). Tiket yang datang dengan mockup jadi: periksa kelengkapan state; yang kurang dibuat atau ditanyakan.
5. **Token dan kerangka** (Prototyper):
   - Token/komponen baru yang sudah disetujui user (langkah 1) → **`build-tokens`**; belum disetujui → **berhenti dan tanya**, jangan menulis nilai mentah sebagai jalan pintas.
   - **`scaffold-prototype`**: `python3 tools/scaffold.py <KODE> ...` dengan layar dan state dari `rencana.md`, platform dan ukuran frame dari memory project.
6. **Prototipe** (Prototyper; Penulis UX untuk teks): `build-components` → `build-screens` → `wire-states` → `wire-interactions` → `write-microcopy` → `design-motion`. Commit kecil yang menyebut KODE dan **push rutin** `git push origin <branch>` supaya pratinjau selalu terbarui. Sebelum menulis, Prototyper mengirim **satu daftar cek silang** ke SPV: layar × state yang akan dibuat, token dan komponen yang dipakai, data contoh dan contract-nya; ragu → tanya, jangan menebak tata letak.
7. **Evaluasi** (QA), berkas kerja di `${TMPDIR:-/tmp}/uiux/<KODE>/`:
   | Urutan | Skill | Ukuran |
   |---|---|---|
   | a | `lint-tokens` | semua |
   | b | `test-states` (screenshot ke `docs/tickets/<KODE>/img/`) | semua |
   | c | `sync-mockup` | semua |
   | d | `check-a11y-live` | semua |
   | e | `evaluate-heuristics` | sedang, besar |
   | f | `walkthrough-cognitive` | besar |
   QA menulis `desain.md` sesuai `report-format.md`: tiap temuan dengan lokasi, kaidah, keparahan, tingkat bukti. Temuan **wajib** → kembali ke langkah 6. Selisih mockup golongan "lainnya" → dicatat **menunggu Lead UI/UX**, bukan diputuskan agen.
8. **`review-code`** (Reviewer; solo: review sendiri dengan daftar cek `reviewer.md`, dicatat bukan independen): diff branch terhadap `origin/<utama>`, screenshot tiap state, dan pratinjau yang bisa dicoba, terhadap AC. Review ditulis di PR. Temuan wajib → kembali ke langkah 6, review ulang sampai bersih. Lewat 2 putaran revisi (tim) → SPV memanggil Planner untuk analisis; rencana sudah direvisi 2 kali dan masih gagal → berhenti dan tanya.
9. **Putuskan selesai, lalu handover** (per tiket). Selesai hanya bila: semua state di `tiket.json` terbuka tanpa error; `lint-tokens`, `check-links`, `update-index --check` bersih; tidak ada temuan wajib terbuka; tiap selisih mockup sudah diperbaiki, diabaikan sesuai toleransi, atau tercatat menunggu Lead; review bersih.
   - **`write-docs-page`** (Release): halaman handover `docs/tiket/<KODE>.html`, tanpa `ISI` tersisa; beranda diperbarui.
   - **`deploy-preview`**: pastikan workflow Terbit selesai dan tiap alamat state di `preview/<KODE>/` terbuka.
   - **`open-pr` (siap review)**: push terakhir, perbarui isi PR (tautan pratinjau, tabel alamat state dari `tools/states.py`, halaman handover, ringkasan `desain.md`, daftar yang menunggu Lead UI/UX), lalu `gh pr ready <n>` / `glab mr update <n> --ready`.
10. **`post-summary`** (Release): komentar tiket per tiket: baris pertama alamat pratinjau prototipe, lalu halaman handover, PR, dan hal yang butuh keputusan (gaya di `report-format.md`).
11. **`move-ticket`**: pindah status ke **Ready To Review**. Tidak pernah Done. **Persetujuan visual dan merge dikerjakan manusia**; setelah merge, `/rilis-tiket` memeriksa penerbitan.
12. **Bersihkan dan ringkas:** hapus worktree tiket buatan sesi ini yang sudah Ready To Review (syarat di `rules.md`); hentikan semua teammate; pastikan semua kunci (`design:*`, `port:*`, `checkout:*`) dilepas.

    | KODE | Ukuran | Status | Pratinjau | Handover | PR | Menunggu Lead UI/UX |
    |---|---|---|---|---|---|---|

## Mode tim
Tiap worker = **teammate** (`rules.md` → Orkestrasi; nama dari tabel "Nama agen"):
| Peran | Model | Catatan |
|---|---|---|
| Planner | `claude-fable-5-2` (jangan isi `model`) | langkah 2 dan eskalasi; dihentikan setelah membalas |
| Information Architect | `claude-sonnet-5-5` | langkah 2 |
| Desainer visual | `claude-opus-5-5` | langkah 3–4; memegang kunci `design:<berkas>` |
| Prototyper (1–3) | `claude-sonnet-5-5` | langkah 5–6; lebih dari satu hanya bila layarnya terpisah, batas berkas disebut di tugas |
| Penulis UX | `claude-sonnet-5-5` | langkah 6: `write-microcopy` |
| QA (1–2) | `claude-sonnet-5-5` | langkah 7 |
| Reviewer | `claude-opus-5-5` | langkah 3 (kritik) dan 8; bukan pembuat prototipe tiket itu |
| Release | `claude-haiku-5-5` | langkah 2 (Draft PR), 9–11 |
Isi tugas: "Ikuti `~/.agent-workflow/uiux/agents/<peran>.md`", kode tiket, worktree, skill yang dijalankan, batas berkas, Acuan tiket, jatah sesi desain/port, folder laporan. **Solo:** sesi ini menjalankan peran-peran itu berurutan sesuai file perannya.

## Berhenti lebih awal / galat
Sebelum berhenti (guard, tanya, galat, user membatalkan): commit dan push pekerjaan yang sudah layak disimpan, lepas semua kunci milik sesi ini, minta teammate melakukan hal sama lalu hentikan mereka, dan laporkan posisi terakhir per tiket (langkah ke berapa, apa yang ditunggu). Pertanyaan wajib (`rules.md`): SPV tanya di chat dengan ringkasan + satu saran.
