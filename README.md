# UIUX-Agent-Workflow

Workflow tiket desain UI/UX beserta **runtime agentic miliknya sendiri**. Tiket desain dikerjakan dari cek tiket, riset secukupnya, mockup, sampai **prototipe interaktif** (HTML, CSS, vanilla JS) yang tersimpan di git, dengan halaman handover untuk developer. Alurnya dari **Todo sampai Ready To Review**. Mockup hanya bahan masuk; kesesuaian visual tetap diputuskan manusia.

Repo ini berisi dua hal:

| Bagian | Isi | Peran |
| --- | --- | --- |
| **Spesifikasi** | `skills/` (5 skill flow + 38 skill khas UI/UX), `agents/` (13 peran), `skills/_shared/` (aturan) | Sumber kebenaran. Tidak bergantung pada alat apa pun |
| **Runtime** | `src/agent/` (perintah `agent`) dan `agent.toml` | Menjalankan spesifikasi itu sendiri: loop agen, alat, izin, gate, dan state dimiliki repo ini |

**Pernyataan dependensi: model bisa diganti, harness dimiliki sendiri.** Runtime tidak bergantung pada Claude Code, coding agent lain, atau framework agen. Model dijangkau hanya lewat satu port (`ModelPort`); mengganti penyedia berarti mengubah `model.provider` di `agent.toml` dan menulis satu adapter. Inti runtime tidak punya dependensi di luar pustaka standar Python; SDK penyedia model adalah tambahan opsional dan hanya diimpor di satu modul.

Status: **agentic-1.0**. Runtime lolos tes dan eval dengan model tiruan; **belum pernah dijalankan terhadap model sungguhan**. Batasnya ditulis jujur di [docs/known-gaps.md](docs/known-gaps.md). Nama 38 skill khas UI/UX masih usulan.

## Daftar isi
1. [Mulai cepat](#mulai-cepat) dan [istilah penting](#istilah-penting) (di halaman ini)
2. [Runtime](docs/runtime.md): arsitektur, cara menjalankan, model izin, alur gate, cara menambah peran, alat, atau adapter
3. [Yang belum dikerjakan](docs/known-gaps.md)
4. [Alur kerja](docs/alur-kerja.md): `/validate-tiket`, `/develop-tiket`, `/rilis-tiket`, `/branch-manager`, `/audit-issue`, ukuran tiket, dan 38 skill khas
5. [Repo prototipe](docs/repo-prototipe.md): bentuk prototipe, token, GitHub Pages, alat `tools/`
6. [Tim agen](docs/tim-agen.md): peran, nama, model
7. [Glosarium](docs/glossary.md) dan [peta konteks](docs/context-map.md): bahasa bersama antara spesifikasi dan kode
8. [Alat](docs/alat.md): skrip `bin/`, konektor, pembersihan berkala
9. [Rancangan dan keputusan](docs/design-summary.md) dan [rencana migrasi agentic](docs/agentic-migration-plan.md)
10. Adapter coding agent (opsional): [pasang](docs/pasang.md), [pagar keamanan](docs/pagar-keamanan.md), [masalah umum](docs/masalah-umum.md)

## Mulai cepat

```bash
git clone https://github.com/roiskhoiron/UIUX-Agent-Workflow ~/UIUX-Agent-Workflow
cd ~/UIUX-Agent-Workflow
pip install -e ".[anthropic]"        # Python 3.11+
agent validate-config                 # spesifikasi dan agent.toml termuat tanpa masalah
agent eval                            # eval per peran dengan model tiruan
```

Siapkan workspace (repo prototipe) dan satu tiket sebagai berkas:

```bash
bash bin/init-design-repo.sh ~/work/desain && cd ~/work/desain && mkdir -p tickets
printf -- '---\njudul: Layar masuk\nstatus: In Progress\nukuran: kecil\n---\n\nIsi tiket dan acceptance criteria.\n' > tickets/UX-1.md
```

Lalu jalankan:

| Perintah | Gunanya |
| --- | --- |
| `agent --provider fake run UX-1` | Menelusuri seluruh flow tanpa model, untuk melihat langkah dan gate-nya |
| `agent run UX-1 --flow validate-tiket` | Cek tiket desain layak dikerjakan (**dry-run**: tidak menulis apa pun) |
| `agent run UX-1 --flow develop-tiket --execute` | Ubah tiket menjadi prototipe; sungguh menulis berkas dan menjalankan alat |
| `agent run UX-1 UX-2 --epic batch-masuk` | Beberapa tiket sebagai satu batch |
| `agent status` | Keadaan tiap tiket dan gate yang menunggu |
| `agent approve <run> --by "Nama" --note "..."` lalu `agent resume <run>` | Manusia memutuskan gate, lalu alur dilanjutkan |
| `agent logs <run>` | Satu baris JSON per langkah: peran, alat, durasi, token, perkiraan biaya |

Kredensial model dibaca dari variabel lingkungan (`ANTHROPIC_API_KEY`) dan tidak pernah ditulis ke log. **Dry-run adalah bawaan** untuk semua yang menulis; `--execute` mematikannya.

Agen berhenti dan menunggu manusia di **gate**: memilih arah konsep (tiket besar), menulis token atau komponen bersama, menerbitkan ke situs publik, pertanyaan yang tidak bisa dijawab peran, dan kegagalan berulang. Persetujuan visual, merge, dan Done tidak pernah dikerjakan runtime.

### Memakai spesifikasi di dalam coding agent (opsional)

Spesifikasi yang sama bisa dipakai sebagai skill di Claude Code, Codex, Gemini CLI, Cursor, atau OpenCode lewat adapter di `adapters/claude-code/`. Di sana flow dipanggil sebagai perintah (`/validate-tiket UX-12`, `/develop-tiket UX-12 --tim`, `/audit-issue "teks"`). Runtime tidak membutuhkan adapter ini.

```bash
bash ~/UIUX-Agent-Workflow/adapters/claude-code/install.sh --scope project --project ~/work/<repo-prototipe>
```

> **Nama perintah sama dengan workflow Mobile.** Bila workflow Mobile terpasang *global* di komputer yang sama, pasang adapter ini **per project** di repo prototipe. `install.sh` berhenti bila akan menimpa skill bernama sama milik pihak lain. Rincian: [Pasang](docs/pasang.md#bersama-workflow-mobile).

## Input, proses, dan output

| Tahap | Isi |
| --- | --- |
| Input | Tiket desain dan acceptance criteria. Platform target dan ukuran frame dari memory project. Mockup dari platform desain. Token dan komponen yang sudah ada. Hasil riset. API contract untuk data contoh |
| Proses | Token dibangun, lalu komponen, layar, state tiap case, dan interaksi. Setelah itu sinkron dengan mockup, evaluasi, halaman dokumentasi, dan PR |
| Output | Prototipe per tiket dengan alamat untuk tiap state. Token hasil bangun untuk tiap platform. Halaman dokumentasi handover. Riwayat git dan PR. Komentar tiket berisi tautan pratinjau |

## Istilah penting

| Istilah | Penjelasan sederhana |
| --- | --- |
| **Repo prototipe** | Repo GitHub tersendiri per proyek, terpisah dari repo aplikasi, terbit di GitHub Pages. Kerangkanya dibuat `bin/init-design-repo.sh` |
| **State** | Satu keadaan layar: `kosong`, `memuat`, `berhasil`, `gagal`, `offline`, atau state khas tiket. Tiap state punya alamat `<layar>.html?state=<nama>` |
| **Token** | Nilai desain bernama (warna, jarak, huruf, gerak) di `tokens/`, format DTCG, dibangun Style Dictionary untuk CSS, Android, dan iOS |
| **Platform desain** | Tempat mockup dibuat: FigCraft MCP (default), Figma MCP resmi, atau Claude Design |
| **Ukuran tiket** | Kecil, Sedang, atau Besar. Menentukan skill mana yang jalan dan dilewati |
| **Kaidah** | Delapan rumpun rujukan (heuristik Nielsen, WCAG 2.2, pedoman platform, …). Tiap keputusan dan temuan menyebut kaidahnya |
| **Tingkat bukti** | Kuat, Sedang, Lemah, atau Hipotesis. Rujukan tidak sama dengan bukti tentang pengguna aplikasi ini |
| **Lead UI/UX** | Manusia yang memilih arah konsep dan menyetujui visual |
| **SPV** | Agen "mandor": membaca tiket, membagi tugas, menjaga gerbang, memutuskan siap review |
| **Gate** | Titik berhenti yang menunggu keputusan manusia (`agent approve` / `agent reject`) |
| **Run** | Satu peran mengerjakan satu skill untuk satu tiket: satu putaran loop agen sampai berhenti |
| **Handoff** | Hasil satu langkah yang diserahkan ke peran berikutnya (bukan "halaman handover" untuk developer) |
| **Guard** | Hook adapter coding agent yang memblokir perintah berbahaya; di runtime perannya dipegang kebijakan izin |
| **Pratinjau** | Salinan situs dari branch PR di `preview/<KODE>/`, untuk dicoba sebelum merge |
| **KODE** | Kode tiket sesuai platform, mis. `UX-12` (Jira), `GH-42`, `GL-42` |

## Isi repo

| Folder | Isi |
| --- | --- |
| `skills/<nama>/SKILL.md` | Lima skill flow dan 38 skill khas UI/UX |
| `skills/_shared/` | Aturan bersama: `rules.md`, `design.md` (bentuk prototipe, token, penerbitan), `kaidah.md`, `skillset.md`, `report-format.md` |
| `agents/` | 13 peran agen (tugas, larangan) |
| `agent.toml` | Konfigurasi runtime: model, anggaran, peran tiap langkah bersama, gate, kebijakan izin |
| `src/agent/` | Runtime, Domain-Driven Design: `workflow`, `execution`, `governance`, `integration`, `interfaces/cli`, `shared` |
| `tests/runtime/` | Tes pytest: domain (murni), application, infrastructure, interfaces |
| `evals/` | Fixture dan penjelasan eval per peran |
| `templates/design-repo/` | Kerangka repo prototipe (workspace runtime): token, `prototypes/shared/`, alat `tools/`, situs dokumentasi, GitHub Actions, delapan berkas kaidah |
| `bin/` | Skrip workflow (tabel di [docs/alat.md](docs/alat.md)) |
| `adapters/claude-code/` | Adapter opsional untuk coding agent: `install.sh`, `hooks/guard.sh`, templat instruksi |
| `tests/*.sh` | Tes spesifikasi, adapter, dan kerangka: `bash tests/run.sh` |
| `docs/` | Panduan lengkap |

## Merawat dokumen ini

README + folder `docs/` adalah pintu masuk untuk pemula. **Setiap perubahan workflow, runtime, atau alat wajib memperbarui README atau halaman `docs/` yang sesuai di commit yang sama.** Pemeriksaan sebelum commit: `ruff check . && mypy && lint-imports && pytest && agent validate-config && agent eval`, dan `bash tests/run.sh` bila spesifikasi atau adapter berubah. `tests/readme_test.sh` gagal bila ada perintah, skill, skrip `bin/`, atau alat `tools/` yang belum disebut di README maupun `docs/*.md`.
