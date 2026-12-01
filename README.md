# UIUX-Agent-Workflow

Tim agen AI coding (Claude Code, Codex, Gemini CLI, Cursor, OpenCode) untuk mengerjakan **tiket desain UI/UX**: dari cek tiket, riset secukupnya, mockup di platform desain, sampai **prototipe interaktif** (HTML, CSS, vanilla JS) yang tersimpan di git, dengan halaman handover untuk developer. Alurnya dari **Todo sampai Ready To Review**. Mockup hanya bahan masuk; kesesuaian visual tetap diputuskan manusia.

Kerangkanya sama dengan [workflow Mobile](https://github.com/roiskhoiron/mobiledev-agent-workflow): empat skill flow, papan kanban, mode Diawasi dan Otonom, pagar keamanan (`guard.sh`), platform tiket dan platform dokumentasi dari memory project. Yang berbeda: hasilnya prototipe, bukan kode aplikasi.

Status: **v1, kerangka lengkap**, siap uji coba di tiket nyata. Nama 38 skill khas UI/UX masih usulan dan bisa berubah setelah uji coba.

## Daftar isi
1. [Mulai cepat](#mulai-cepat) dan [istilah penting](#istilah-penting) (di halaman ini)
2. [Alur kerja](docs/alur-kerja.md): `/validate-tiket`, `/develop-tiket`, `/rilis-tiket`, `/branch-manager`, `/audit-issue`, ukuran tiket, dan 38 skill khas
3. [Repo prototipe](docs/repo-prototipe.md): bentuk prototipe, token, GitHub Pages, alat `tools/`
4. [Tim agen](docs/tim-agen.md): peran, nama, model
5. [Pagar keamanan](docs/pagar-keamanan.md): yang diblokir guard, kapan agen berhenti dan bertanya
6. [Alat](docs/alat.md): skrip `bin/`, konektor, pembersihan berkala
7. [Pasang](docs/pasang.md)
8. [Masalah umum](docs/masalah-umum.md)
9. [Rancangan dan keputusan](docs/design-summary.md): yang diputuskan, yang masih terbuka
10. Runtime agentic (dalam pengerjaan di branch `develop`): [rencana migrasi](docs/agentic-migration-plan.md), [glosarium](docs/glossary.md), [peta konteks](docs/context-map.md)

## Mulai cepat

```bash
git clone https://github.com/roiskhoiron/UIUX-Agent-Workflow ~/UIUX-Agent-Workflow
bash ~/UIUX-Agent-Workflow/install.sh --scope project --project ~/work/<repo-prototipe>
bash ~/UIUX-Agent-Workflow/tests/run.sh     # harus "ALL PASS"
```

Lalu ketik perintah ini di coding agent-mu (di Claude Code: `/nama-perintah`), dari folder repo prototipe:

| Perintah | Gunanya di UI/UX |
| --- | --- |
| `/validate-tiket KODE... [--solo\|--tim]` | Cek tiket desain layak dikerjakan: kebutuhan jelas, mockup atau rujukan tersedia, token dan komponen mencukupi. Hasil: laporan validasi + komentar tiket |
| `/develop-tiket KODE... [--solo\|--tim] [--batch]` | Ubah mockup menjadi prototipe: token, komponen, layar, state tiap case, interaksi, evaluasi, halaman dokumentasi, PR. Tiket ke Ready To Review |
| `/rilis-tiket KODE...` | Tindak lanjut feedback: kembalikan ke Todo, revisi kecil, uji kegunaan; setelah merge oleh manusia, pastikan token terbangun dan situs terbit |
| `/branch-manager --rilis KODE` | Rilis token dan komponen per versi: selisih token, catatan rilis, tag |
| `/audit-issue "teks" [--solo\|--tim] [lampiran...]` | Bandingkan aplikasi yang berjalan dengan prototipe dan mockup, **hanya-baca**. Hasil: laporan + saran tiket |

```text
/validate-tiket UX-12
/develop-tiket UX-12 UX-15 --tim
/rilis-tiket UX-12
/branch-manager --rilis UX-40
/audit-issue "tombol simpan di layar profil beda dengan desain" --solo
```

Perintah pertama di sebuah project akan **bertanya dulu** (sekali, lalu disimpan di memory project): platform tiket, platform dokumentasi, platform desain (default FigCraft), platform target dan ukuran frame, repo prototipe, dan siapa Lead UI/UX.

> **Nama perintah sama dengan workflow Mobile.** Bila workflow Mobile terpasang *global* di komputer yang sama, pasang workflow ini **per project** di repo prototipe (seperti contoh di atas) dan pasang Mobile per project di repo aplikasi. `install.sh` berhenti bila akan menimpa skill bernama sama milik pihak lain. Rincian: [Pasang](docs/pasang.md#bersama-workflow-mobile).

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
| **Guard** | Hook yang memblokir perintah berbahaya sebelum dijalankan |
| **Pratinjau** | Salinan situs dari branch PR di `preview/<KODE>/`, untuk dicoba sebelum merge |
| **KODE** | Kode tiket sesuai platform, mis. `UX-12` (Jira), `GH-42`, `GL-42` |

## Isi repo

| Folder | Isi |
| --- | --- |
| `skills/<perintah>/SKILL.md` | Lima skill flow dan 38 skill khas UI/UX |
| `skills/_shared/` | Aturan bersama: `rules.md`, `design.md` (bentuk prototipe, token, penerbitan), `kaidah.md`, `skillset.md`, `report-format.md` |
| `agents/` | 13 peran agen (model, tugas, larangan) |
| `bin/` | Skrip workflow (tabel di [docs/alat.md](docs/alat.md)) |
| `hooks/guard.sh` | Pagar keamanan |
| `templates/design-repo/` | Kerangka repo prototipe: token, `prototypes/shared/`, alat `tools/`, situs dokumentasi, workflow GitHub Actions, delapan berkas kaidah, tiket contoh |
| `templates/` | Instruksi agen dan jembatan guard OpenCode |
| `tests/` | Tes skrip, guard, pemasang, dan kerangka: `bash tests/run.sh` |
| `docs/` | Panduan lengkap |

## Merawat dokumen ini

README + folder `docs/` adalah pintu masuk untuk pemula. **Setiap perubahan workflow atau alat wajib memperbarui README atau halaman `docs/` yang sesuai di commit yang sama.** `tests/readme_test.sh` gagal bila ada perintah, skill, skrip `bin/`, atau alat `tools/` yang belum disebut di README maupun `docs/*.md`.
