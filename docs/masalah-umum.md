# Masalah umum

| Gejala | Sebab | Jalan keluar |
| --- | --- | --- |
| `install.sh` berhenti: "nama skill/agen berikut sudah dipakai pihak lain" | Workflow lain (biasanya Mobile) memakai nama yang sama di folder itu | Pasang per project: `--scope project --project <repo-prototipe>`; lihat [Pasang](pasang.md#bersama-workflow-mobile) |
| Agen bertanya platform tiket, platform desain, ukuran frame | Perintah pertama di project ini | Jawab sekali; disimpan di memory project |
| "DIBLOKIR oleh guard: push langsung ke 'main' di repo prototipe" | Agen mencoba push ke branch utama | Memang dilarang: buka PR, manusia yang merge |
| "DIBLOKIR oleh guard: … adalah kode aplikasi produksi" | Path ada di `app-roots.txt` | Workflow ini hanya menulis ke repo prototipe |
| FigCraft tidak menjawab | Figma Desktop atau plugin FigCraft tidak terbuka | Buka keduanya, lalu ulangi; atau beri mockup sebagai gambar |
| `test-states`: "Chromium untuk Playwright belum terpasang" | Browser Playwright belum diunduh | `npx playwright install chromium` di repo prototipe |
| `test-states`: "state … tidak dikenal layar" | Daftar state di `tiket.json` dan `<layar>.js` berbeda | Samakan keduanya |
| `compare-shots`: `ukuran-beda` | Mockup diekspor bukan 1x atau bukan seukuran frame | Ekspor ulang 1x seukuran frame |
| CI **Periksa** gagal di "Hasil bangun token cocok" | `tokens/` berubah tanpa `npm run tokens` | Jalankan `npm run tokens`, commit `build/`, `tokens.css`, `docs/tokens.html` |
| Pratinjau 404 | Pages belum dinyalakan, workflow Terbit belum selesai, atau PR dari fork | Lihat `gh run list --workflow Terbit`; Pages dinyalakan manusia sekali |
| Halaman terbit tanpa gaya | Ada tautan berawalan `/` | `python3 tools/check-links.py` |
| Agen tidak mau menambah warna baru | Token baru = berhenti dan tanya | Setujui (atau tolak) di chat; keputusan dicatat di `rencana.md` |
| Kunci sesi desain "dipegang" padahal tidak ada yang bekerja | Kunci milik proses yang masih hidup | `bin/design-lock.sh who design:<berkas>`; proses mati → kunci bebas sendiri |

---
[← kembali ke README](../README.md)
