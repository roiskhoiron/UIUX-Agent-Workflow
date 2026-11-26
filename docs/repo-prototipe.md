# Repo prototipe

Prototipe hidup di **repo GitHub tersendiri per proyek**, terpisah dari repo aplikasi, dan terbit lewat GitHub Pages. Setiap hasil kerja agen berakhir sebagai alamat yang bisa dibuka, bukan berkas yang harus diunduh. Kerangkanya ada di `templates/design-repo/` dan disalin dengan `bin/init-design-repo.sh`.

## Membuat repo prototipe

```bash
# 1. Buat repo kosong di GitHub (oleh manusia), clone, lalu:
bash ~/UIUX-Agent-Workflow/bin/init-design-repo.sh ~/work/<repo-prototipe>
cd ~/work/<repo-prototipe> && git add -A && git commit -m "chore: kerangka repo prototipe" && git push
# 2. Settings → Pages → Deploy from a branch → gh-pages, folder / (root)   (setelah workflow Terbit jalan sekali)
# 3. Daftarkan untuk pembersihan berkala dan pagar:
echo ~/work/<repo-prototipe> >> ~/.agent-workflow/design-roots.txt
echo ~/work/<repo-aplikasi>  >> ~/.agent-workflow/app-roots.txt
```

Commit pertama boleh langsung ke branch utama karena dikerjakan manusia; sesudah itu semua perubahan lewat PR. `init-design-repo.sh` tidak pernah menimpa berkas yang sudah ada; `--update-tools` memperbarui `tools/` dan `state.js` dari versi kerangka terbaru.

## Bentuk prototipe

```text
<repo-prototipe>/
  index.html              beranda: daftar tiket dan tautannya
  tokens/                 sumber token, JSON format DTCG
  build/                  hasil Style Dictionary per platform
  prototypes/
    shared/               tokens.css, komponen bersama, frame.css, state.js
    <KODE>/
      tiket.json          daftar layar dan state tiket
      index.html          daftar layar dan state tiket
      <layar>.html
      <layar>.css
      <layar>.js          state dan interaksi
      data/               data contoh dari contract
  docs/                   halaman handover dan dokumen kerja
  tools/                  alat
  .github/workflows/      pemeriksaan PR dan penerbitan ke GitHub Pages
  .nojekyll               agar GitHub Pages menyajikan berkas apa adanya
```

Lima aturan bentuk: **setiap state punya alamat**; **state hidup di satu tempat** (satu objek state dan satu fungsi render per layar); **frame hanya patokan ukuran**; **tanpa framework**; **prototipe adalah rujukan, bukan kode produksi**.

Contoh hidup: `prototypes/CONTOH-1/` (layar Masuk dengan lima state) ikut di kerangka.

## Token dan Style Dictionary

| Keluaran | Dipakai oleh | Bentuk |
| --- | --- | --- |
| CSS custom properties | Prototipe dan Frontend web | `build/css/tokens.css` |
| Android | Mobile Android | `build/android/colors.xml`, `dimens.xml`, `integers.xml` |
| iOS | Mobile iOS | `build/ios/Tokens.swift` |

Empat aturan: **satu format** (DTCG, `$value` dan `$type`); **prototipe hanya memakai token**; **token baru lewat tiket** (agen berhenti dan bertanya); **git adalah acuan** (variabel di platform desain disinkronkan dari `tokens/`).

## Alat di `tools/`

| Alat | Gunanya |
| --- | --- |
| `scaffold.py` | Kerangka prototipe tiket baru atau layar baru |
| `update-index.py` | Daftar tiket di beranda dan daftar layar di tiap tiket |
| `handover.py` | Halaman handover `docs/tiket/<KODE>.html` |
| `states.py` | Daftar alamat tiap state (untuk tiket dan PR) |
| `gen-token-docs.py` | `docs/tokens.html` dari `tokens/` |
| `sync-tokens.cjs` | Menyalin hasil bangun CSS ke `prototypes/shared/` (dipanggil `npm run tokens`) |
| `lint-tokens.py` | Nilai warna atau ukuran mentah di CSS |
| `check-links.py` | Tautan relatif dan tidak putus |
| `test-states.cjs` | Buka tiap alamat state, cek error, screenshot frame |
| `a11y-check.cjs` | Saringan aksesibilitas WCAG 2.2 AA (bukan audit penuh) |
| `compare-shots.cjs` | Ukur selisih piksel mockup dan prototipe |
| `capture.cjs` | Screenshot halaman web yang berjalan |

## GitHub Pages

| Cara membuka | Bentuk | Dipakai untuk |
| --- | --- | --- |
| Alamat satu state | `https://<org>.github.io/<repo>/prototypes/<KODE>/<layar>.html?state=gagal` | Tautan di tiket dan review satu case |
| Alamat prototipe penuh | `https://<org>.github.io/<repo>/prototypes/<KODE>/` | Mencoba alur dari awal sampai akhir |
| Pratinjau PR | `https://<org>.github.io/<repo>/preview/<KODE>/prototypes/<KODE>/` | Review sebelum merge |
| Clone dan jalankan lokal | `git clone`, lalu `npx serve .` | Membaca kode atau bekerja tanpa internet |

Enam aturan penerbitan:
1. **Pratinjau sebelum merge.** Tiap PR diterbitkan ke `preview/<KODE>/` oleh workflow **Terbit**. Setelah merge, alamat tetapnya `prototypes/<KODE>/` dan pratinjau dihapus.
2. **Semua tautan relatif.**
3. **Hasil bangun token ikut di-commit.** Workflow **Periksa** menolak PR bila `build/` tidak cocok dengan `tokens/`.
4. **Penerbitan dikerjakan workflow, bukan agen.** Agen membuka PR, manusia yang merge.
5. **Situs GitHub Pages bersifat publik**, kecuali organisasi memakai GitHub Enterprise Cloud. Repo privat tidak membuat situsnya privat.
6. **Data contoh tidak pernah berisi data asli.**

Catatan teknis: penerbitan memakai branch `gh-pages` (bukan artefak Pages), karena pratinjau tiap PR harus bisa hidup berdampingan dengan situs utama. Pratinjau berisi salinan seluruh situs dari branch PR, sehingga tautan relatif ke `shared/` dan `docs/` tetap bekerja.

## Situs dokumentasi

| Halaman situs | Isi | Berkas di repo |
| --- | --- | --- |
| Beranda | Daftar tiket, tautan prototipe penuh, dan tautan tiap state | `index.html` |
| Token | Warna, tipografi, dan jarak, beserta nama token di tiap platform | `docs/tokens.html`, dibangkitkan dari `tokens/` |
| Komponen | Tiap komponen dengan semua variannya, bisa dicoba langsung | `docs/komponen.html` dan `prototypes/shared/` |
| Pola | Pola lintas layar: form, daftar, keadaan kosong, dan error | `docs/pola.html` |
| Tiket | Tujuan, tautan tiap state, token yang dipakai, perilaku, dan catatan per platform | `docs/tiket/<KODE>.html` |
| Riset dan kaidah | Temuan riset lintas tiket dan file rujukan kaidah | `docs/design/riset/` dan `docs/design/kaidah/` |

Dokumen kerja per tiket: `docs/tickets/<KODE>/validasi.md`, `riset.md`, `rencana.md`, `konsep.md`, `desain.md`, dan `img/` (screenshot tiap state).

---
[← kembali ke README](../README.md)
