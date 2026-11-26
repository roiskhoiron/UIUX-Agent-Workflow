---
name: setup-design
description: Memastikan pengaturan desain project tercatat di memory project - platform desain (default FigCraft MCP), lokasi berkas desain, platform target, ukuran frame, repo prototipe dan status situsnya, serta Lead UI/UX - dan repo prototipe punya kerangka. Dipakai di awal semua flow. Use when setting up the UI/UX workflow for a project; kata kunci - setup desain, platform desain, ukuran frame, repo prototipe.
---
**Bidang:** mockup dan prototipe · **Alat:** tidak ada · **Dipakai di:** prasyarat `/validate-tiket` dan `/develop-tiket`

Baca dulu: `~/.agent-workflow/uiux/skills/_shared/rules.md` (→ Lokasi, tabel kunci memory project), `~/.agent-workflow/uiux/skills/_shared/design.md` (→ Platform desain, Repo prototipe dan GitHub Pages).

## Langkah
1. Baca memory project. Untuk tiap kunci yang **belum ada**, kumpulkan saran dulu, lalu tanya user **sekali** (satu pesan untuk semua yang kurang) dan simpan sebagai memory project tipe `reference`:
   | Kunci | Saran bawaan | Cara mengumpulkan saran |
   |---|---|---|
   | Platform desain | FigCraft MCP | konektor desain yang tersedia di sesi (FigCraft, Figma MCP resmi, Claude Design) |
   | Lokasi berkas desain | tidak ada | tautan di tiket |
   | Platform target | tidak ada | tiket, repo aplikasi |
   | Ukuran frame | android 360 × 800, ios 393 × 852, web 1440 × 900 | mengikuti platform target |
   | Repo prototipe | folder saat ini bila punya `tokens/` dan `prototypes/` | `git remote -v`, branch utama dari `git symbolic-ref refs/remotes/origin/HEAD` |
   | Alamat GitHub Pages + **publik/privat** | publik (anggap publik sampai dipastikan) | `gh api repos/<owner>/<repo>/pages` (hanya GET) |
   | Lead UI/UX | tidak ada | tanya |
   Tanpa jawaban lain untuk platform desain → FigCraft.
2. **Platform desain terjangkau?** Panggil satu operasi baca. FigCraft: butuh Figma Desktop dan plugin-nya terbuka; gagal → beri tahu user apa yang perlu dibuka. Tidak ada konektor desain sama sekali → catat "mockup lewat gambar/tautan dari user" di memory project.
3. **Repo prototipe punya kerangka?** Cek `tokens/`, `prototypes/shared/state.js`, `tools/scaffold.py`, `docs/design/kaidah/`. Belum → jelaskan ke user dan, setelah "ya":
   `"$UIUX_WORKFLOW_DIR/bin/init-design-repo.sh" <folder worktree branch chore/<KODE atau setup>>` → commit → PR. Agen tidak push ke branch utama; **menyalakan GitHub Pages dikerjakan manusia** (README repo prototipe).
4. **Folder kode aplikasi produksi** yang ada di komputer ini: sarankan user menambahkannya ke `~/.agent-workflow/app-roots.txt` (satu path per baris) supaya guard menolak tulisan ke sana; dan repo prototipe ke `design-roots.txt` untuk pembersihan berkala. Agen menulis berkas itu hanya setelah user setuju.
5. Situs **publik** → ingatkan sekali: desain yang belum dirilis tidak diterbitkan tanpa izin (`rules.md` → Selalu berhenti dan tanya), dan `data/` tidak pernah berisi data asli.

## Keluaran
Memory project lengkap; satu baris ringkasan pengaturan di laporan flow yang memanggil.

## Tidak boleh
Mengubah pengaturan GitHub Pages atau visibilitas repo. Menyimpan kredensial di memory project.
