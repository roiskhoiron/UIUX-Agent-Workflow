# Pagar keamanan

> Halaman ini menjelaskan guard untuk coding agent (`adapters/claude-code/hooks/guard.sh`). Di runtime agentic, pagar yang sama dijalankan `PermissionPolicy` di dalam loop: lihat [Runtime](runtime.md#permission-model).

**Selalu diblokir oleh guard** (juga di mode otonom, di semua coding agent yang hook-nya dipasang `install.sh`):
- **Menulis ke kode aplikasi produksi**: edit file dan perintah git yang mengubah repo di folder yang terdaftar di `~/.agent-workflow/app-roots.txt` (diisi user, satu path per baris). Membaca tetap boleh.
- Di repo prototipe (repo yang punya `tokens/` dan `prototypes/shared/`): push ke `main`/`master`, dan `gh pr merge` / `glab mr merge`.
- Push ke `gh-pages` di repo mana pun, dan mengubah pengaturan GitHub Pages lewat `gh api`.
- Push branch ke selain `origin`; force-push atau hapus `main`/`master`/`develop`. Pengecualian: tag `vX.Y.Z` eksplisit.
- `rm -r` di luar folder project, kecuali `node_modules`, `laporan-uji`, `test-results`, `playwright-report` di worktree lain repo yang sama atau di repo dari `design-roots.txt`, serta isi `/tmp/uiux/`.
- Memindah tiket ke status di luar daftar status project (`jira-transitions.json`, `ticket-status.json`; Done tidak pernah ada di sana), dan menutup issue.
- Edit file di worktree primary repo yang punya worktree tambahan; worktree di luar folder sejajar checkout; `git worktree remove --force`.
- Membuka tab/workspace/project Orca baru.
- Mode audit (`/audit-issue`): semua penulisan ke repo, git remote, dan platform tiket.

**Dijaga aturan skill (bukan guard):**
- Token dan komponen bersama (`tokens/`, `prototypes/shared/`) hanya diubah setelah user setuju.
- Arah konsep dipilih Lead UI/UX; persetujuan visual oleh Lead UI/UX.
- Desain yang belum dirilis tidak diterbitkan ke situs publik tanpa izin (pratinjau terbit begitu PR dibuka).
- Data contoh selalu rekaan; screenshot tidak memuat data asli.
- Agen tidak mengubah berkas desain milik tiket lain, dan saat audit tidak mengubah berkas desain sama sekali.
- Agen tidak mengarang sumber, angka, atau jawaban pengguna.

**Agen selalu berhenti dan bertanya** bila: akan menambah atau mengubah token atau komponen bersama; akan menerbitkan desain yang belum dirilis ke situs publik; harus memilih arah konsep; ada selisih mockup dan prototipe di luar toleransi; mockup atau rujukan tidak ada; sesi platform desain dipakai pihak lain; riset butuh manusia; atau kredensial tidak ditemukan.

**Batas guard yang perlu diketahui:** guard memeriksa tool edit dan teks perintah shell. Tulisan lewat shell (`sed -i`, `>`) tidak tertangkap, dan tool konektor platform desain tidak diperiksa (namanya berbeda antar-platform). Dua hal itu dijaga aturan skill.

---
[← kembali ke README](../README.md)
