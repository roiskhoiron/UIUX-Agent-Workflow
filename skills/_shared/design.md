# Bentuk prototipe, token, platform desain, dan penerbitan

Dibaca oleh semua skill bidang mockup dan prototipe, evaluasi, dan handoff. Aturan umum: `rules.md`.

## Bentuk prototipe
Prototipe = halaman web biasa tanpa framework, satu folder per tiket, bisa dibuka langsung di browser.

```text
<repo prototipe>/
  index.html              beranda: daftar tiket (dibangkitkan tools/update-index.py)
  tokens/                 sumber token, JSON format DTCG
  build/                  hasil Style Dictionary per platform (css/, android/, ios/)
  prototypes/
    shared/               tokens.css, components.css, frame.css, state.js
    <KODE>/
      tiket.json          daftar layar dan state (dibaca semua alat)
      index.html          daftar layar dan state tiket
      <layar>.html        markup: satu blok per case
      <layar>.css         gaya khas layar, hanya token
      <layar>.js          state dan interaksi
      data/contoh.js      data contoh mengikuti contract (selalu rekaan)
  docs/                   halaman handover dan dokumen kerja
  tools/                  alat (scaffold, lint, uji, pembanding)
  .github/workflows/      periksa.yml, terbit.yml
```

**Lima aturan bentuk:**
1. **Setiap state punya alamat**: `<layar>.html?state=kosong`, lalu `memuat`, `berhasil`, `gagal`, `offline`, dan state khas tiket. Alamat itu dipakai di tiket, dokumentasi, dan uji otomatis. Daftar state per layar ada di `tiket.json` dan harus sama dengan `states` di `<layar>.js`.
2. **State hidup di satu tempat**: tiap layar memanggil `Proto.layar({ states, awal, buat(nama), render(state) })` sekali. Interaksi memanggil `Proto.ubah(tambalan)` atau `Proto.ke(nama)`; hanya `render` yang menyentuh DOM.
3. **Frame hanya patokan ukuran**: lebar dan tinggi dari memory project (Ukuran frame), ditulis di `tiket.json`. Frame tidak meniru bilah status, tombol sistem, atau komponen native.
4. **Tanpa framework**: tanpa bundler, tanpa modul ES, tanpa dependensi runtime. Skrip klasik, supaya berjalan dari `file://`, localhost, dan GitHub Pages. Satu-satunya yang dibangun adalah token.
5. **Prototipe adalah rujukan, bukan kode produksi**: developer menulis ulang di platformnya; Frontend web tidak menyalin berkas prototipe ke produk.

**Aturan tambahan penulisan:**
- **Semua tautan relatif.** Tidak ada `href`/`src` berawalan `/` (`tools/check-links.py`).
- **Data contoh tidak pernah berisi data asli**: nama, nomor, email, dan foto di `data/` selalu rekaan, karena situs bisa dibuka siapa saja. Bentuknya mengikuti API contract tiket; sumber contract disebut di komentar berkas.
- Tunda tiruan memakai `Proto.tunda(ms, fn)` (bukan `setTimeout` langsung), supaya uji otomatis bisa mematikannya dengan `?tunda=0`.
- Gerak menghormati `prefers-reduced-motion` (sudah diatur `frame.css`).

## Alat di repo prototipe
Dijalankan dari akar worktree tiket.

| Perintah | Gunanya | Dipakai skill |
|---|---|---|
| `python3 tools/scaffold.py KODE --judul "..." --layar a,b --platform <p> [--lebar N --tinggi N] [--state ...]` | Kerangka tiket baru | `scaffold-prototype` |
| `python3 tools/scaffold.py KODE --tambah-layar c` | Tambah layar | `build-screens` |
| `npm run tokens` | `tokens/` → `build/`, `prototypes/shared/tokens.css`, `docs/tokens.html` | `build-tokens` |
| `python3 tools/lint-tokens.py [PATH]` | Nilai warna/ukuran mentah di CSS | `lint-tokens` |
| `python3 tools/check-links.py` | Tautan relatif dan tidak putus | `deploy-preview`, `review-code` |
| `python3 tools/update-index.py [--check]` | Daftar di beranda dan di tiket | `write-docs-page` |
| `node tools/test-states.cjs [KODE] [--out DIR] [--base URL]` | Buka tiap state, cek error, screenshot frame | `test-states`, `deploy-preview`, `publish-docs` |
| `node tools/a11y-check.cjs [KODE] [--url URL]` | Saringan WCAG 2.2 AA | `check-a11y-live` |
| `node tools/compare-shots.cjs --mockup DIR --prototipe DIR --out DIR` | Ukur selisih screenshot | `sync-mockup`, `compare-design` |
| `node tools/capture.cjs URL --out berkas.png` | Screenshot halaman web yang berjalan | `capture-live` |
| `python3 tools/handover.py KODE` | Halaman handover `docs/tiket/<KODE>.html` | `write-docs-page` |
| `python3 tools/states.py KODE --base URL --format md` | Daftar alamat tiap state | `open-pr`, `post-summary` |

`npm install` hanya perlu untuk `npm run tokens` dan uji Playwright (`npx playwright install chromium` sekali). Repo prototipe belum punya kerangka → `"$UIUX_WORKFLOW_DIR/bin/init-design-repo.sh" <folder>` (lihat `setup-design`).

## Token dan Style Dictionary
Token ditulis sekali di `tokens/*.json`, lalu dibangun menjadi berkas untuk prototipe dan tiap platform target.

| Keluaran | Dipakai oleh | Berkas |
|---|---|---|
| CSS custom properties | Prototipe dan Frontend web | `build/css/tokens.css` (disalin ke `prototypes/shared/tokens.css`) |
| Android | Mobile Android | `build/android/colors.xml`, `dimens.xml`, `integers.xml` (px → dp; ukuran huruf → sp) |
| iOS | Mobile iOS | `build/ios/Tokens.swift` |

**Empat aturan token:**
1. **Satu format**: DTCG dengan `$value` dan `$type`, tidak dicampur format lain. Satuan sumber selalu px.
2. **Prototipe hanya memakai token**: nilai warna atau ukuran mentah di CSS adalah temuan `lint-tokens`. Token semantik (`color.action.primary`) dipakai di CSS; warna dasar (`color.base.*`) hanya sebagai sasaran alias.
3. **Token baru lewat tiket**: menambah atau mengubah token termasuk tindakan yang **berhenti dan bertanya**.
4. **Git adalah acuan**: folder `tokens/` menjadi sumber; variabel di platform desain disinkronkan **dari** sana, bukan sebaliknya.

## Platform desain
Mockup dibuat di platform desain yang tercatat di memory project, default **FigCraft MCP**. Pilihan lain: Figma MCP resmi, Claude Design. Pengguna tidak wajib mengoperasikan alat desain: agen yang mengerjakan, pengguna memberi arahan dan me-review.

- **Ditanya sekali** (`setup-design`). Tanpa jawaban lain, pilihannya FigCraft.
- **FigCraft bekerja di atas Figma**: butuh Figma Desktop dan plugin-nya terbuka di komputer itu. "Tidak wajib membuka Figma" berlaku bagi pengguna; agen tetap memerlukannya. Konektor tidak terjangkau → berhenti dan tanya, jangan mengarang mockup.
- **Satu agen per berkas desain**: kunci `design:<berkas>` (`rules.md` → Sumber daya bersama).
- Nama tool konektor berbeda antar-platform: pakai yang tersedia di sesi. Tidak ada konektor desain sama sekali → mockup diminta dari user sebagai gambar/tautan, dan itu dicatat di laporan.
- Ekspor mockup untuk pembanding: PNG **1x seukuran frame**, satu berkas per layar dan state, nama `<layar>--<state>.png` (sama dengan keluaran `test-states`).

## Sinkron mockup dan prototipe
Setiap layar dan state di prototipe punya padanan di mockup, dan sebaliknya. `sync-mockup` membandingkan keduanya sebelum Ready To Review.

| Yang dibandingkan | Aturan |
|---|---|
| Struktur (elemen apa, urutannya, pengelompokannya) | **Harus sama** |
| Teks | **Harus sama**, huruf demi huruf |
| Token (warna, jarak, ukuran huruf, radius) | **Harus sama**: nilai di mockup = nilai token |
| Render huruf (anti-alias, kerning, tinggi baris sub-piksel) | **Diabaikan**: alat desain dan browser merender huruf berbeda |
| Sisanya (bayangan, pembulatan, ikon) | **Diputuskan Lead UI/UX**: ditulis di laporan, agen tidak memutuskan sendiri |

`compare-shots.cjs` hanya mengukur piksel; penggolongan selisih ke baris tabel di atas dikerjakan agen dan dicatat di `desain.md`. Untuk tiket kecil urutannya boleh dibalik: ubah prototipe dulu, lalu mockup disinkronkan.

## Repo prototipe dan GitHub Pages
| Cara membuka | Bentuk | Dipakai untuk |
|---|---|---|
| Alamat satu state | `https://<org>.github.io/<repo>/prototypes/<KODE>/<layar>.html?state=gagal` | Tautan di tiket dan review satu case |
| Alamat prototipe penuh | `https://<org>.github.io/<repo>/prototypes/<KODE>/` | Mencoba alur dari awal sampai akhir |
| Pratinjau PR | `https://<org>.github.io/<repo>/preview/<KODE>/prototypes/<KODE>/<layar>.html?state=gagal` | Review sebelum merge |
| Clone dan jalankan lokal | `git clone`, lalu `npx serve .` | Membaca kode atau bekerja tanpa internet |

**Enam aturan penerbitan:**
1. **Pratinjau sebelum merge**: tiap PR diterbitkan workflow Terbit ke `preview/<KODE>/` (salinan seluruh situs dari branch PR; `<KODE>` = bagian akhir nama branch). Alamatnya ditulis di PR dan komentar tiket. Setelah merge atau PR ditutup, pratinjau dihapus dan alamat tetapnya `prototypes/<KODE>/`.
2. **Semua tautan relatif**, supaya halaman berjalan sama di GitHub Pages, di pratinjau, dan di localhost.
3. **Hasil bangun token ikut di-commit**; CI (`periksa.yml`) memeriksa bahwa `build/`, `tokens.css`, dan `docs/tokens.html` cocok dengan `tokens/`.
4. **Penerbitan dikerjakan workflow, bukan agen**: agen membuka PR, manusia yang merge, GitHub Actions yang menerbitkan. Agen tidak mengubah pengaturan Pages dan tidak push ke `gh-pages`.
5. **Situs GitHub Pages bersifat publik**, kecuali organisasi memakai GitHub Enterprise Cloud. Tanpa itu, menerbitkan desain yang belum dirilis = **berhenti dan tanya** (termasuk pratinjau PR: begitu PR dibuka, situsnya terbit).
6. **Data contoh tidak pernah berisi data asli.**

## Posisi terhadap Product Designer di workflow produksi tiket
Workflow produksi tiket punya peran Product Designer yang membuat mockup **secukupnya untuk menulis tiket**. Di sini desain dikerjakan **sampai final**: semua state dan interaksi, menjadi prototipe.

| Aspek | Product Designer di produksi tiket | Workflow UI/UX ini |
|---|---|---|
| Pemicu | Epic baru | Tiket desain di papan kanban |
| Kedalaman | Alur dan mockup secukupnya | Semua state dan interaksi, sampai menjadi prototipe |
| Hasil | Tautan mockup di epic | Prototipe interaktif di git, halaman dokumentasi, dan token |
| Cocok untuk | Perubahan di layar yang sudah ada | Fitur dengan banyak layar baru, komponen baru, atau perombakan tampilan |

Aturan pembagian: epic yang butuh komponen baru atau banyak layar baru → workflow produksi tiket membuat **tiket desain** lebih dulu, dan tiket Mobile serta Frontend web **diblokir** oleh tiket desain itu. `/validate-tiket` di sini memeriksa tautan blokir itu dan menyebutnya di laporan.
