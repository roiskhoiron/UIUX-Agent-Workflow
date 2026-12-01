# Pengembangan UIUX-Agent-Workflow

Repo ini memuat **spesifikasi** workflow tiket desain UI/UX (skill, peran, flow) dan **runtime agentic** yang menjalankannya (`src/agent`, perintah `agent`). Spesifikasi adalah sumber kebenaran; runtime memuatnya sebagai konfigurasi. Kerangka repo prototipe disalin `bin/init-design-repo.sh`; pemasang untuk coding agent lain ada di `adapters/claude-code/` (opsional). Panduan pemakai ada di `README.md` dan `docs/`.

## Susunan

| Lokasi | Isi |
| --- | --- |
| `skills/<nama>/SKILL.md` | 5 skill flow + 38 skill khas UI/UX |
| `skills/_shared/` | Aturan bersama; dirujuk lewat `~/.agent-workflow/uiux/skills/_shared/` |
| `agents/` | 13 peran |
| `src/agent/` | Runtime agentic, Domain-Driven Design: `workflow`, `execution`, `governance`, `integration`, `interfaces/cli`, `shared` |
| `agent.toml` | Konfigurasi runtime: model, anggaran, peran tiap langkah bersama, gate, kebijakan izin |
| `tests/runtime/`, `evals/` | Tes pytest dan fixture eval |
| `adapters/claude-code/` | Adapter opsional untuk coding agent: `install.sh`, `hooks/guard.sh`, templat instruksi |
| `bin/` | Skrip workflow (kunci, mode audit, port, kerangka repo, pembersihan) |
| `templates/design-repo/` | Kerangka repo prototipe, termasuk `tools/` dan `docs/design/kaidah/` |

## Aturan saat mengubah repo ini

- Setelah mengubah `skills/`, `agents/`, `bin/`, `templates/`, atau `adapters/`: `bash tests/run.sh` harus "ALL PASS".
- Setelah mengubah `src/`, `agent.toml`, `skills/`, atau `agents/`: `ruff check . && mypy && lint-imports && pytest && agent validate-config && agent eval` harus lolos.
- Arah dependensi runtime: interfaces → application → domain; infrastructure mengimplementasikan port milik application. Domain tidak mengimpor lapisan lain dan tidak melakukan I/O. SDK penyedia model hanya di `agent.integration.infrastructure`. Dijaga import-linter.
- Nama kelas dan metode runtime mengikuti `docs/glossary.md`. Istilah baru masuk glosarium di commit yang sama.
- Skill dan agen merujuk repo lewat jangkar `~/.agent-workflow/uiux`, bukan path tetap. Jangan menulis path pengguna atau nama project.
- Jangan menulis nama tool khusus satu coding agent di `skills/` (mis. nama tool MCP): perbedaan antar-alat diurus adapter (`adapters/claude-code/`) dan `agent.toml`.
- Skill baru atau berganti nama: perbarui `skills/_shared/skillset.md`, tabel di `docs/alur-kerja.md`, dan `tests/skills_test.sh` (jumlah dan daftar bidang).
- `templates/design-repo/` harus tetap lulus alatnya sendiri: setelah mengubah `tokens/`, jalankan `npm run tokens` di sana dan commit hasil bangunnya. CSS di kerangka hanya memakai token.
- Aturan "berhenti dan tanya" (token/komponen bersama, penerbitan ke situs publik, arah konsep, persetujuan visual) dan larangan menulis ke kode aplikasi tidak boleh dilemahkan.
- Berkas kaidah (`templates/design-repo/docs/design/kaidah/`) hanya memuat klaim yang bertaut ke sumbernya. Jangan menambah angka atau kutipan dari ingatan.
