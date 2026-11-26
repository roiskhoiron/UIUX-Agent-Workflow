# Pengembangan UIUX-Agent-Workflow

Repo ini adalah **sumber** workflow tiket desain UI/UX, bukan tempat workflow dijalankan. Pengguna memasangnya lewat `install.sh`, dan kerangka repo prototipe disalin `bin/init-design-repo.sh`. Panduan pemakai ada di `README.md` dan `docs/`.

## Susunan

| Lokasi | Isi |
| --- | --- |
| `skills/<nama>/SKILL.md` | 5 skill flow + 38 skill khas UI/UX |
| `skills/_shared/` | Aturan bersama; dirujuk lewat `~/.agent-workflow/uiux/skills/_shared/` |
| `agents/` | 13 peran |
| `hooks/guard.sh` | Pagar keamanan, diturunkan dari guard workflow Mobile |
| `bin/` | Skrip workflow (kunci, mode audit, port, kerangka repo, pembersihan) |
| `templates/design-repo/` | Kerangka repo prototipe, termasuk `tools/` dan `docs/design/kaidah/` |
| `install.sh` | Pemasang per coding agent |

## Aturan saat mengubah repo ini

- Setelah mengubah `skills/`, `agents/`, `bin/`, `hooks/`, `templates/`, atau `install.sh`: `bash tests/run.sh` harus "ALL PASS".
- Skill dan agen merujuk repo lewat jangkar `~/.agent-workflow/uiux`, bukan path tetap. Jangan menulis path pengguna atau nama project.
- Jangan menulis nama tool khusus satu coding agent di `skills/` (mis. nama tool MCP): perbedaan antar-alat diurus `install.sh` dan `guard.sh`.
- Skill baru atau berganti nama: perbarui `skills/_shared/skillset.md`, tabel di `docs/alur-kerja.md`, dan `tests/skills_test.sh` (jumlah dan daftar bidang).
- `templates/design-repo/` harus tetap lulus alatnya sendiri: setelah mengubah `tokens/`, jalankan `npm run tokens` di sana dan commit hasil bangunnya. CSS di kerangka hanya memakai token.
- Aturan "berhenti dan tanya" (token/komponen bersama, penerbitan ke situs publik, arah konsep, persetujuan visual) dan larangan menulis ke kode aplikasi tidak boleh dilemahkan.
- Berkas kaidah (`templates/design-repo/docs/design/kaidah/`) hanya memuat klaim yang bertaut ke sumbernya. Jangan menambah angka atau kutipan dari ingatan.
