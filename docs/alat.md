# Alat

## Skrip `bin/` (repo workflow)

| Skrip | Gunanya |
| --- | --- |
| `design-lock.sh` | Kunci sumber daya bersama: sesi platform desain (`design:<berkas>`), port (`port:<n>`), worktree (`checkout:<path>`). Satu agen pada satu waktu; kunci milik proses yang sudah mati dianggap bebas |
| `preview-port.sh` | Memilih port server pratinjau lokal yang bebas (4100–4199) dan menguncinya |
| `audit-mode.sh` | Menyalakan/mematikan mode audit hanya-baca untuk sesi `/audit-issue` |
| `init-design-repo.sh` | Menyalin kerangka repo prototipe; `--update-tools` memperbarui alat |
| `housekeeping.sh` | Pembersihan berkala: `node_modules` yang lama tidak disentuh, laporan uji lama, berkas kerja sementara |

Alat untuk prototipe sendiri (`scaffold.py`, `test-states.cjs`, `lint-tokens.py`, …) ada di `tools/` **repo prototipe**: lihat [Repo prototipe](repo-prototipe.md#alat-di-tools).

## Sumber daya bersama

| Mobile | UI/UX |
| --- | --- |
| Device, dikunci satu agen pada satu waktu | Sesi platform desain, satu agen pada satu waktu, dan port server pratinjau |

`tools/test-states.cjs` dan `tools/a11y-check.cjs` membuka server sendiri di port acak, jadi beberapa agen bisa menguji bersamaan tanpa kunci port.

## Konektor dan alat luar

| Alat | Dipakai untuk | Wajib? |
| --- | --- | --- |
| Platform desain: **FigCraft MCP** (default; butuh Figma Desktop dan plugin-nya), Figma MCP resmi, atau Claude Design | Mockup, ekspor pembanding | Tidak wajib: tanpa konektor, mockup diberikan user sebagai gambar/tautan |
| Style Dictionary (`npm install` di repo prototipe) | Membangun token | Hanya saat token berubah |
| Playwright + Chromium (`npx playwright install chromium`) | Uji tiap state, aksesibilitas, pembanding | Ya, untuk evaluasi |
| `gh` / `glab` | PR, status workflow, board | Ya |
| Konektor Atlassian | Hanya bila project memakai Jira | Tidak |
| `@axe-core/playwright` | Pemeriksaan aksesibilitas tambahan; digabung otomatis bila terpasang | Tidak |

## Pembersihan berkala

`housekeeping.sh` membersihkan repo yang terdaftar di `~/.agent-workflow/design-roots.txt` (beserta worktree-nya): `node_modules/` yang tidak disentuh 14 hari, isi `laporan-uji/`, `test-results/`, `playwright-report/` yang lebih dari 7 hari, dan `/tmp/uiux/` yang lebih dari 7 hari. `tokens/`, `build/`, `prototypes/`, dan `docs/` tidak pernah disentuh (hasil bangun token ikut di-commit). Dilewati bila ada agen yang memegang kunci. Di macOS dijadwalkan `install.sh` lewat launchd; di sistem lain jadwalkan sendiri dengan cron. `--dry-run` hanya menampilkan yang akan dihapus.

---
[← kembali ke README](../README.md)
