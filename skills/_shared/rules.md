# Aturan bersama tim agen UI/UX

Berlaku untuk semua agen dan skill (`/validate-tiket`, `/develop-tiket`, `/rilis-tiket`, `/branch-manager`, `/audit-issue`, dan 38 skill khas UI/UX), juga saat hanya satu agen yang bekerja. Bentuk prototipe, token, platform desain, dan penerbitan: `design.md` di folder ini.

## Lokasi
- Repo workflow terpasang di jangkar netral `~/.agent-workflow/uiux` (symlink dibuat `install.sh`, sama untuk semua coding agent). Dokumen bersama: `~/.agent-workflow/uiux/skills/_shared/<file>.md`; peran agen: `~/.agent-workflow/uiux/agents/<peran>.md`.
- Skrip workflow: `$UIUX_WORKFLOW_DIR/bin/<skrip>`. Jika `UIUX_WORKFLOW_DIR` kosong, isi dengan folder repo:
  `export UIUX_WORKFLOW_DIR="$(cd ~/.agent-workflow/uiux && pwd -P)"`
  Tiap panggilan shell = shell baru: ulangi export ini di awal panggilan yang memakai skrip.
- Alat prototipe (`tools/<alat>`) ada **di repo prototipe**, bukan di repo workflow: dijalankan dari akar worktree tiket.
- State lokal (bukan di repo): `${AGENT_WORKFLOW_STATE:-$HOME/.agent-workflow}/`: daftar status tiket (`jira-transitions.json` untuk Jira, `ticket-status.json` untuk GitHub/GitLab), kunci (`locks/`), `app-roots.txt` (folder kode aplikasi produksi, diisi user: guard menolak tulisan ke sana), `design-roots.txt` (folder repo prototipe, untuk pembersihan berkala).
- **Lokasi khusus project tidak pernah ditulis di konfigurasi global.** Agen membaca **memory project**: di Claude Code = memory project; di coding agent lain = `~/.agent-workflow/projects/<nama-repo>/MEMORY.md` (buat bila belum ada; satu entri per baris: kunci, nilai, fungsi). Juga `## Catatan agen` di file instruksi project. Belum ada → tanya user sekali, simpan sebagai memory project tipe `reference`, lalu pakai.

**Kunci memory project yang dipakai workflow ini:**

| Kunci | Contoh nilai | Ditanyakan oleh |
|---|---|---|
| Platform tiket | Jira `UX` + cloudId; GitHub Projects `owner/repo` + nomor project; GitLab; tanpa platform | checklist Platform tiket di bawah |
| Platform dokumentasi | `repo` (default: berkas di `docs/tickets/<KODE>/` repo prototipe), Claude Docs, Confluence | checklist Platform dokumentasi |
| Platform desain | FigCraft MCP (default), Figma MCP resmi, Claude Design | `setup-design` |
| Lokasi berkas desain | alamat berkas atau proyek di platform desain | `setup-design` |
| Platform target | android, ios, web (boleh lebih dari satu) | `setup-design` |
| Ukuran frame | android 360 × 800, ios 393 × 852, web 1440 × 900 | `setup-design` |
| Repo prototipe | path checkout, `owner/repo`, branch utama, alamat GitHub Pages, situs publik atau privat | `setup-design` |
| Lead UI/UX | nama orang yang memilih arah konsep dan menyetujui visual | `setup-design` |
| Sumber dokumen | business discovery, API contract, hasil riset lama: path atau link + fungsinya | sinkron sumber di flow |
| Data pemakaian | alat dan cara aksesnya, atau "tidak ada" | `read-analytics` |
| Akses pengguna | ada atau tidak, lewat siapa | `plan-interview`, `plan-usability-test` |

## Platform tiket (cek pertama, sekali per project)
Workflow **tidak** menetapkan platform tiket default. "Tiket", "komentar tiket", dan "pindah status" di semua skill dijalankan lewat adapter platform yang dipilih user untuk project ini.

**Checklist di awal setiap perintah** (sebelum membaca tiket):
1. Baca memory project → kunci **Platform tiket**.
2. Belum ada (= `none`, nilai awal) → **berhenti dan tanya user** sebelum langkah lain. Jangan menebak dari konektor yang kebetulan terpasang.
3. User bingung → tawarkan board bawaan host git repo prototipe (`git remote -v`): GitHub → **GitHub Projects**; GitLab → **GitLab Issue Board**. Opsi lain: **Jira**, atau **tanpa platform** (manual).
4. Simpan jawaban: platform, identitas board, format KODE tiket. Lalu jalankan **Setup status tiket** di bawah (kecuali tanpa platform).
5. Cek koneksi adapter (tabel); gagal → berhenti dan tanya.

| Operasi | Jira | GitHub Projects | GitLab Issue Board | Tanpa platform |
|---|---|---|---|---|
| Cek koneksi | konektor Atlassian: info pengguna | `gh auth status` | `glab auth status` | tidak ada |
| KODE tiket | `UX-123` | `GH-123` (issue `#123`) | `GL-123` (issue `#123`) | kode bebas dari user, mis. `TASK-1` |
| Baca tiket + komentar | baca issue | `gh issue view <n> --comments` | `glab issue view <n> --comments` | teks dari user di chat |
| Cari tiket terkait | cari dengan JQL | `gh issue list --search` | `glab issue list --search` | tanya user |
| Komentar tiket | tambah komentar | `gh issue comment <n>` | `glab issue note <n>` | teks komentar ditulis di chat untuk user |
| Pindah status | transisi (id dari `jira-transitions.json`) | `gh project item-edit --single-select-option-id` (id dari `ticket-status.json`) | `glab issue update <n> --label/--unlabel` (label dari `ticket-status.json`) | tidak ada; sebut status yang disarankan di chat |

Nama tool konektor Jira berbeda antar-pemasangan: pakai yang tersedia di sesi. Done/tutup issue **tidak pernah** dilakukan agen di platform mana pun.

## Platform dokumentasi (sekali per project)
Dokumen kerja per tiket punya lokasi default di **repo prototipe**, sehingga ikut ter-review di PR dan terbit bersama situs:

| Dokumen | Lokasi default | Ditulis oleh |
|---|---|---|
| Laporan validasi | `docs/tickets/<KODE>/validasi.md` | `/validate-tiket` |
| Hasil riset tiket | `docs/tickets/<KODE>/riset.md` | skill riset |
| Alur pengguna dan rencana desain | `docs/tickets/<KODE>/rencana.md` | `/develop-tiket` langkah 2 |
| Arah konsep dan kritiknya | `docs/tickets/<KODE>/konsep.md` | `explore-concepts`, `critique-concepts` |
| Laporan evaluasi | `docs/tickets/<KODE>/desain.md` | `/develop-tiket` langkah 7 |
| Screenshot tiap state | `docs/tickets/<KODE>/img/` | `test-states` |
| Halaman handover | `docs/tiket/<KODE>.html` | `write-docs-page` |

Memory project menyebut platform lain (Claude Docs, Confluence) → dokumen kerja ditulis di sana dan link-nya dicatat di `docs/tickets/<KODE>/README.md`; halaman handover dan screenshot **tetap** di repo. Belum tercatat → tanya sekali; tanpa jawaban lain, pakai `repo`. Format tiap dokumen: `report-format.md`.

## Tim dan model
| Agen | Model | Tugas | Tidak boleh |
|---|---|---|---|
| SPV | opus (`claude-opus-5-5`) | bagi tugas, jatah sesi desain dan port, putuskan selesai | menulis prototipe |
| Validator | opus (`claude-opus-5-5`) | `/validate-tiket`; mode tim = SPV validasi | menulis prototipe |
| Planner | fable (`claude-fable-5-2`) | rencana desain tiket mode tim, analisis eskalasi; atas panggilan SPV | repo, tiket, platform desain, memerintah agen lain |
| UX Researcher | opus (`claude-opus-5-5`) | bidang riset dan literatur | memutuskan desain, berpura-pura menjadi pengguna, menulis tiket |
| Information Architect | sonnet (`claude-sonnet-5-5`) | bidang strategi dan struktur | menulis prototipe, tiket |
| Desainer visual | opus (`claude-opus-5-5`) | arah konsep dan mockup di platform desain | memilih arah konsep, kode prototipe, tiket |
| Prototyper | sonnet (`claude-sonnet-5-5`) | token, komponen, layar, state, interaksi, gerak | tiket, platform desain, token/komponen bersama tanpa izin |
| Penulis UX | sonnet (`claude-sonnet-5-5`) | `write-microcopy` | mengubah alur atau tata letak, tiket |
| QA (pemeriksa aksesibilitas dan kegunaan) | sonnet (`claude-sonnet-5-5`) | bidang evaluasi | memperbaiki prototipe sendiri, tiket, push |
| Reviewer | opus (`claude-opus-5-5`) | review diff, screenshot tiap state, dan pratinjau terhadap AC | review pekerjaan sendiri, menyetujui visual |
| Release | haiku (`claude-haiku-5-5`) | Draft PR, halaman handover, pratinjau, komentar dan geser tiket, catatan rilis | Done, merge, push ke branch utama atau `gh-pages` |
| Auditor | opus (`claude-opus-5-5`) | `/audit-issue`: aplikasi berjalan vs prototipe vs mockup | menulis repo, tiket, platform desain |
| PjM | sonnet (`claude-sonnet-5-5`) | `/validate-tiket` tim: tiket terkait, PR terbuka, risiko bentrok | menulis tiket, PR |

Management (SPV, Validator, Planner, Reviewer, Release) memutuskan dan berbicara ke luar: platform tiket, platform dokumentasi, git remote. Spesialis (UX Researcher, Information Architect, Desainer visual, Prototyper, Penulis UX, QA) bekerja di bidangnya dan melapor ke SPV. **Keputusan visual dan pilihan arah konsep selalu milik manusia (Lead UI/UX)**, bukan agen mana pun. Model diubah di `~/.agent-workflow/uiux/agents/<peran>.md` (frontmatter `model:` berlaku di Claude Code; agen lain memakai model sesinya sendiri).

## Mode kerja
- **Diawasi**: sesi biasa, user menyetujui izin.
- **Otonom**: bypass permission. Pagar di bawah tetap aktif di kedua mode.

## Selalu diblokir (hook `guard.sh`)
- **Menulis ke kode aplikasi produksi**: edit file atau perintah git yang mengubah repo di folder yang terdaftar di `app-roots.txt`. Prototipe adalah rujukan; developer menulis ulang di platformnya.
- Di repo prototipe: `git push` ke branch utama (`main`/`master`), `gh pr merge` / `glab mr merge`. Agen membuka PR; manusia yang merge.
- `git push` ke `gh-pages` dan mengubah pengaturan GitHub Pages lewat `gh api`. Penerbitan dikerjakan workflow Terbit.
- `git push` ke remote selain `origin`; force-push atau hapus `main`/`master`/`develop`. Pengecualian: tag versi `vX.Y.Z` yang ditulis eksplisit.
- `rm -r` di luar folder project. Pengecualian: `node_modules`, `laporan-uji`, `test-results`, `playwright-report` di worktree lain repo yang sama atau di repo dari `design-roots.txt`; isi `/tmp/uiux/` bebas.
- Memindah tiket ke status di luar daftar status project (Done tidak pernah ada di sana), dan menutup issue.
- Edit file di worktree primary repo yang punya worktree tambahan; `git worktree add` di luar folder sejajar checkout; `git worktree remove` selain worktree tiket `<repo>-<nomor>` atau dengan `--force`; `git worktree move`.
- Membuka terminal/agen sendiri atau membuat project/workspace Orca baru: agen tambahan selalu **teammate** (lihat Orkestrasi).
- Mode audit (`/audit-issue`): semua penulisan ke repo, git remote, dan platform tiket.

Jangan mencari jalan memutar. Jika diblokir, laporkan pesannya ke SPV/user. Guard tidak menangkap tulisan lewat shell (`sed -i`, `>`): tidak menulis ke kode aplikasi dan tidak menulis saat audit tetap tanggung jawab agen.

## Selalu berhenti dan tanya
1. **Menambah atau mengubah token** (`tokens/`) **atau komponen bersama** (`prototypes/shared/`). Sebut token/komponennya, alasannya, dan tiket lain yang ikut terdampak.
2. **Menerbitkan desain yang belum dirilis ke situs publik.** GitHub Pages bersifat publik kecuali organisasi memakai GitHub Enterprise Cloud; repo privat tidak membuat situsnya privat. Status situs dibaca dari memory project (Repo prototipe); belum tercatat → tanya sebelum PR pertama dibuka.
3. **Memilih arah konsep** (tiket besar) dan **menyetujui visual**: keputusan Lead UI/UX.
4. Selisih mockup dan prototipe di luar toleransi (`design.md` → Sinkron mockup).
5. Mockup atau rujukan desain tidak ada untuk tiket yang membutuhkannya.
6. Sesi platform desain atau berkas desain sedang dipakai agen/orang lain: tunggu atau minta izin ambil alih.
7. Riset membutuhkan manusia (wawancara, uji kegunaan) dan belum ada hasilnya: agen menyiapkan panduan, lalu berhenti.
8. Kredensial tidak ditemukan.

Cara tanya:
- Teammate: tanya ke SPV lewat pesan dan tunggu jawabannya; SPV yang bertanya ke user.
- SPV/sesi utama: tanya di chat dan tunggu jawaban.

## Periksa dulu, lalu tanya
Sebelum bertanya, kumpulkan fakta sendiri (git log, `tokens/`, `docs/komponen.html`, tiket terkait, berkas desain). Ajukan pertanyaan dengan ringkasan temuan dan **satu saran**. Baca dulu `## Catatan agen` di file instruksi project. Agen tidak menulis file itu sendiri: jawaban user + temuan diberikan sebagai blok `## Catatan agen` siap tempel. Kredensial tidak pernah dicatat.

## Workspace & worktree
- **Repo prototipe** = repo GitHub tersendiri per proyek, terpisah dari repo aplikasi. Lokasi checkout, remote, dan branch utama dari memory project.
- **Checkout utama** repo prototipe tidak diubah agen begitu ada worktree tambahan (guard). Tiap tiket punya **worktree tiket** sendiri sejajar checkout: `<repo>-<nomor>` (nomor = angka KODE):
  `git -C <checkout> fetch origin` lalu `git -C <checkout> worktree add ../<repo>-<nomor> -b <jenis>/<KODE> origin/<utama>`
  Tulis path apa adanya, tanpa variabel (guard memeriksa teks perintah). Sudah ada → pakai, jangan buat ulang; cek `git rev-list --count HEAD..origin/<utama>`: tertinggal → laporkan jumlah commit lalu tanya rebase/merge atau lanjut.
- **Jenis branch:** `design/<KODE>` (tiket desain), `fix/<KODE>` (perbaikan prototipe), `tokens/<KODE>` (tiket khusus token/komponen bersama), `docs/<KODE>`, `chore/<KODE>`. Nama branch selalu diakhiri KODE: workflow Terbit memakainya untuk `preview/<KODE>/`.
- Tiket berbeda jalan **paralel** di worktree masing-masing. Beberapa Prototyper di satu tiket hanya bila layarnya terpisah (batas berkas disebut di tugas).
- **Kunci checkout:** sebelum mengubah berkas di worktree tiket, `AGENT_LOCK_PID=$PPID "$UIUX_WORKFLOW_DIR/bin/design-lock.sh" acquire checkout:<path> <KODE>`; dipegang pihak lain → solo, atau berhenti dan tanya. Lepas saat selesai/berhenti.
- **Hapus worktree tiket** setelah tiket Ready To Review, hanya yang dibuat sesi ini, bila `git -C <worktree> status --porcelain` kosong dan `git -C <worktree> log @{u}..` kosong: `git -C <checkout> worktree remove ../<repo>-<nomor>` (tanpa `--force`; branch tetap ada). Syarat tidak terpenuhi → biarkan dan sebut di laporan.
- **Orca** (bila dipakai): root project hanya untuk audit, tanya, `/rilis-tiket`, dan `/branch-manager`; kerja di workspace domain yang dibuka user (`$ORCA_WORKTREE_ID`). Agen tidak membuat project/repo/workspace Orca baru.

## Sumber daya bersama
Satu agen pada satu waktu, lewat `design-lock.sh` (selalu diawali `AGENT_LOCK_PID=$PPID` di panggilan shell yang sama):

| Sumber daya | Kunci | Siapa yang memakai |
|---|---|---|
| Sesi platform desain (satu berkas desain) | `design:<nama berkas atau proyek>` | Desainer visual, `sync-mockup`, `revise-prototype` |
| Port server pratinjau lokal | `"$UIUX_WORKFLOW_DIR/bin/preview-port.sh" acquire <owner>` → nomor port (`port:<n>`) | Prototyper, Reviewer |
| Worktree tiket | `checkout:<path>` | semua yang menulis berkas |

Owner = `<KODE>-<peran><n>` (mis. `UX-12-desainer1`). Dipegang pihak lain → tunggu atau tanya user; jangan memakai sesi/port orang lain. `tools/test-states.cjs` dan `tools/a11y-check.cjs` membuka server sendiri di port acak: tidak butuh kunci port.

## Orkestrasi (mode `--tim`)
SPV sebagai lead; tiap worker = **teammate** Claude Code (agent teams), tampil sebagai panel split di tab SPV.
- **Coding agent selain Claude Code:** agent teams tidak tersedia → `--tim` jatuh ke **solo**: satu sesi menjalankan peran-peran berurutan, tiap peran mengikuti `~/.agent-workflow/uiux/agents/<peran>.md` sebagai instruksi; frontmatter `model:` diabaikan. Sebut di laporan bahwa mode tim diganti solo.
- **Syarat:** sesi SPV jalan dengan teammate mode (`claude --teammate-mode auto`, atau `/config` → Teammate mode = auto). Mati → tanya user: buka ulang, atau lanjut solo.
- **Panggil:** tool Agent dengan `name: "<Nama>-<Label><n>"` (tabel di bawah), `subagent_type: <peran>`, dan `model` sesuai peran (Planner: jangan isi `model`, frontmatter yang berlaku). Prompt: "Ikuti `~/.agent-workflow/uiux/agents/<peran>.md`" + tugas (kode tiket, worktree, batas berkas, skill yang dijalankan, jatah sesi desain/port, folder laporan).
- **Lapor & tanya:** teammate mengirim hasil dan pertanyaan ke SPV lewat pesan.
- **Pantau sampai tuntas (wajib, SPV):** tunggu dalam rentang terbatas (±10 menit), tulis satu baris status ke user tiap rentang. Teammate diam lebih dari satu rentang → minta status; tetap diam → cek jejaknya (commit, berkas laporan, kunci yang dipegang); macet → lepas kuncinya, hentikan, tugaskan ulang.
- Tugas dianggap selesai hanya bila hasilnya terbukti ada (commit ter-push, berkas laporan, screenshot), bukan sekadar pesan "selesai". Hasil terbukti → hentikan teammate itu.
- **Pakai ulang:** tugas lanjutan untuk agen yang sama → kirim pesan ke nama yang sama; pekerjaan paralel → nama berikutnya.

**Nama agen** (di laporan/komentar ditulis `<Nama> (<Label><n>)`):
| Peran | `subagent_type` | Label | Nama berurutan |
|---|---|---|---|
| SPV | `spv` | SPV | Pak Darmo |
| Validator | `validator` | Validator | Kang Jajang |
| Planner | `planner` | Planner | Pak Sastro |
| UX Researcher | `ux-researcher` | Riset | Bu Ratmi |
| Information Architect | `information-architect` | IA | Pak Harjo |
| Desainer visual | `desainer-visual` | Desainer | Neng Lilis |
| Prototyper | `prototyper` | Prototyper | Maman, Ujang, Tarjo, Asep |
| Penulis UX | `penulis-ux` | Penulis | Mbak Wulan |
| QA | `qa` | QA | Paijo, Euis, Ningsih |
| Reviewer | `reviewer` | Reviewer | Mbah Karto |
| Release | `release` | Release | Sutini |
| Auditor | `auditor` | Auditor | Cecep, Dadang |
| PjM | `pjm` | PjM | Bu Sumi |

## Git
- Commit menyebut kode tiket (mis. `design: UX-12 state gagal layar masuk`).
- Push hanya branch tiket ke `origin`: `git push origin <jenis>/<KODE>`. Tidak pernah branch utama, tidak pernah `gh-pages`, tidak pernah force.
- **Hasil bangun token ikut di-commit**: setelah `tokens/` berubah, `npm run tokens` lalu commit `build/`, `prototypes/shared/tokens.css`, dan `docs/tokens.html` di commit yang sama. CI menolak bila tidak cocok.
- Tag versi `vX.Y.Z` (rilis token dan komponen) dibuat Release di `/branch-manager` setelah PR rilis di-merge manusia. Tag tidak pernah di-force atau dihapus.

## Setup status tiket (sekali per project)
Hanya status **Todo**, **In Progress**, dan **Ready To Review** yang boleh dipakai agen (jangan pernah Done / tutup issue). Hook menolak pindah status sebelum project punya daftar. Tulis daftar lewat shell (bukan tool edit), gabungkan dengan isi lama.

**Jira.** Ambil daftar transisi satu tiket project itu lewat konektor, tunjukkan tabel `id → nama status` ke user, user memilih id untuk Todo, In Progress, dan Ready To Review. Simpan:
```bash
S=${AGENT_WORKFLOW_STATE:-$HOME/.agent-workflow}; F="$S/jira-transitions.json"
mkdir -p "$S" && { [ -s "$F" ] || echo '{}' > "$F"; } &&
jq '. + {"UX":{"allow":["11","21","31"],"names":{"11":"Todo","21":"In Progress","31":"Ready To Review"}}}' "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```

**GitHub Projects.** `gh project field-list <nomor> --owner <owner> --format json` → field Status + id opsinya; ID project dari `gh project view <nomor> --owner <owner> --format json --jq .id`. User memilih id opsi (kolom Ready To Review dibuat user bila belum ada). Simpan:
```bash
S=${AGENT_WORKFLOW_STATE:-$HOME/.agent-workflow}; F="$S/ticket-status.json"
mkdir -p "$S" && { [ -s "$F" ] || echo '{}' > "$F"; } &&
jq '.github += {"PVT_xxx":{"allow":["opt1","opt2","opt3"],"names":{"opt1":"Todo","opt2":"In Progress","opt3":"Ready To Review"}}}' "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```
Pindah status: `gh project item-edit --project-id <PVT_xxx> --id <item> --field-id <status-field> --single-select-option-id <opt>`.

**GitLab Issue Board.** Kolom board = label. `glab label list` → user memilih label. Simpan:
```bash
S=${AGENT_WORKFLOW_STATE:-$HOME/.agent-workflow}; F="$S/ticket-status.json"
mkdir -p "$S" && { [ -s "$F" ] || echo '{}' > "$F"; } &&
jq '.gitlab += {"group/repo":{"allow":["status::todo","status::in-progress","status::ready-to-review"]}}' "$F" > "$F.tmp" && mv "$F.tmp" "$F"
```
Pindah status: `glab issue update <n> --unlabel <lama> --label <baru>`.

**Tanpa platform.** Tidak ada setup; agen menyebut status yang disarankan di chat dan user yang memindah.

## Gaya tulis (laporan, komentar tiket, pertanyaan)
Bahasa Indonesia, singkat padat, ramah pemula; tabel dan diagram mermaid lebih dulu daripada paragraf. Setiap keputusan desain dan temuan evaluasi menyebut **kaidah** dan **tingkat bukti** (`kaidah.md`). Komentar tiket: humanis, orang pertama "aku", baris pertama memuat link laporan atau pratinjau. Detail format: `report-format.md`. Kredensial tidak pernah ditulis ke dokumen, tiket, atau PR.
