# Rancangan dan keputusan

Repo ini mengimplementasikan rancangan "Draft: Agent Workflow UI/UX". Halaman ini mencatat keputusan yang dipakai, pilihan implementasi yang tidak tertulis di rancangan, dan hal yang masih terbuka.

## Keputusan dari rancangan (dipakai apa adanya)

| Hal | Keputusan | Alasan |
| --- | --- | --- |
| Acuan token | Folder `tokens/` di git, format DTCG | Style Dictionary membaca berkas, dan perubahan token terlacak per tiket |
| Lokasi prototipe | Repo GitHub tersendiri per proyek | Riwayat desain terpisah dari kode aplikasi, dan kode prototipe tidak mudah tersalin ke produk |
| Penerbitan | GitHub Pages dari branch utama, lewat GitHub Actions | Tiap tiket dan tiap state punya alamat tetap |
| Pratinjau sebelum merge | Subfolder `preview/<KODE>/` | Reviewer bisa mencoba sebelum merge |
| Halaman handover | HTML statis di `docs/`, tanpa Storybook di awal | Repo bisa dijalankan tanpa instalasi |
| Menjalankan lokal | `npx serve`, tanpa langkah build | Hasil bangun token ikut di-commit |
| Ukuran frame awal | Android 360 × 800, iOS 393 × 852, web 1440 × 900 | Titik awal yang umum, bisa diubah di memory project |
| Toleransi sinkron dengan mockup | Struktur, teks, dan token harus sama. Selisih render huruf diabaikan. Sisanya diputuskan Lead UI/UX | Alat desain dan browser merender huruf secara berbeda |

## Pilihan implementasi (tidak tertulis di rancangan)

| Hal | Pilihan | Alasan | Bisa diubah? |
| --- | --- | --- | --- |
| Bentuk 38 skill | Tiap skill khas = skill tersendiri (`skills/<nama>/SKILL.md`), dibaca flow saat sampai di langkahnya | Bisa dipanggil langsung, dan flow tidak memuat semuanya sekaligus | Ya |
| Langkah bersama (`setup-board`, `read-ticket`, `open-pr`, …) | Bukan skill terpisah; didefinisikan di `skillset.md` dan flow | Di workflow Mobile pun berupa langkah, bukan skill | Ya |
| Alat prototipe | Tinggal di `tools/` repo prototipe, bukan di repo workflow | CI repo prototipe harus jalan tanpa workflow terpasang | Tidak disarankan |
| Daftar state | `prototypes/<KODE>/tiket.json` sebagai satu sumber untuk semua alat | Alamat state di tiket, uji, dan handover tidak boleh berbeda | Ya |
| Skrip prototipe | Skrip klasik, data contoh di `data/contoh.js` | Halaman tetap jalan dari `file://`; modul ES dan `fetch` JSON tidak | Ya |
| Penerbitan | Branch `gh-pages`, bukan artefak Pages | Pratinjau per PR harus hidup berdampingan dengan situs utama | Ya, bila pratinjau dipindah ke tempat lain |
| Isi pratinjau | Salinan seluruh situs di `preview/<KODE>/` | Tautan relatif ke `shared/` dan `docs/` tetap bekerja | |
| Laporan validasi di git | `/validate-tiket` membuat worktree + branch tiket dan meng-commit `validasi.md` di sana | Dokumen kerja default tinggal di repo, dan `/develop-tiket` melanjutkan branch yang sama | Ya (platform dokumentasi lain) |
| `/branch-manager --rilis` | Rilis token dan komponen per versi + tag `vX.Y.Z` | Developer butuh titik pasti untuk mengambil `build/`; rancangan hanya menyebut skill set-nya | Ya |
| QA | Peran "pemeriksa aksesibilitas dan kegunaan" memakai nama agen `qa` | Sejajar dengan tabel langkah `/develop-tiket` di rancangan | |
| Pagar "menulis ke kode aplikasi" | Daftar folder di `app-roots.txt`, diisi user | Guard tidak bisa menebak repo mana yang produksi | |
| Pagar "token dan komponen bersama" | Aturan skill (berhenti dan tanya), **bukan** guard | Sejajar dengan "upload prod" di Mobile; bisa diperketat jadi guard bila sering dilanggar | Ya |
| Pemeriksaan aksesibilitas | Saringan bawaan tanpa dependensi + axe bila terpasang | Repo tetap ringan; saringan mesin tidak pernah disebut "lulus WCAG" | Ya |

## Yang masih terbuka

- Apakah organisasi memakai GitHub Enterprise Cloud? Jika tidak, apakah desain boleh terbit di situs publik? (Sampai dijawab, agen menganggap situs **publik** dan bertanya sebelum menerbitkan desain yang belum dirilis.)
- Apa nama organisasi dan repo prototipe untuk proyek pilot?
- Apakah FigCraft MCP lolos uji coba di berkas desain tim? (Skill tidak menyebut nama tool konektor; bagian platform desain belum pernah dijalankan terhadap FigCraft sungguhan.)
- Siapa Lead UI/UX yang memilih arah konsep dan menyetujui visual?
- Apakah tim punya akses ke pengguna untuk wawancara dan uji kegunaan?
- Data pemakaian apa yang bisa diberikan ke agen, dan lewat alat apa?
- Siapa yang menulis dan merawat file rujukan kaidah di `docs/design/kaidah/`? (Kerangka menyertakan draf awal delapan berkas; tautan sumbernya perlu diperiksa manusia.)
- **Baru, dari implementasi:** nama perintah yang sama dengan workflow Mobile membuat keduanya tidak bisa dipasang global bersamaan. Pilihannya: tetap per project (sekarang), atau memberi awalan pada salah satu.

---
[← kembali ke README](../README.md)
