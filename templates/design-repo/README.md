# Repo prototipe dan handover desain

Repo ini menyimpan hasil kerja desain UI/UX per tiket: **prototipe interaktif** (HTML, CSS, vanilla JS), **token**, dan **halaman handover** untuk developer. Semuanya terbit di GitHub Pages, jadi tiap hasil kerja berakhir sebagai alamat yang bisa dibuka.

Kerangka ini dibuat oleh [UIUX-Agent-Workflow](https://github.com/roiskhoiron/UIUX-Agent-Workflow). Agen mengerjakan tiket lewat `/validate-tiket`, `/develop-tiket`, `/rilis-tiket`, dan `/audit-issue`; manusia me-review, menyetujui visual, dan merge.

## Membuka

| Cara | Alamat | Dipakai untuk |
| --- | --- | --- |
| Satu state | `https://<org>.github.io/<repo>/prototypes/<KODE>/<layar>.html?state=gagal` | Tautan di tiket, review satu case |
| Prototipe penuh | `https://<org>.github.io/<repo>/prototypes/<KODE>/` | Mencoba alur dari awal sampai akhir |
| Pratinjau PR | `https://<org>.github.io/<repo>/preview/<KODE>/prototypes/<KODE>/` | Review sebelum merge |
| Lokal | `git clone`, lalu `npx serve .` | Membaca kode, bekerja tanpa internet |

Tidak ada langkah build untuk menjalankan: hasil bangun token ikut di-commit.

## Isi

```text
index.html              beranda: daftar tiket (dibangkitkan tools/update-index.py)
tokens/                 sumber token, JSON format DTCG ($value, $type)
build/                  hasil Style Dictionary: css/, android/, ios/
prototypes/
  shared/               tokens.css, components.css, frame.css, state.js
  <KODE>/
    tiket.json          daftar layar dan state tiket (dibaca semua alat)
    index.html          daftar layar dan state
    <layar>.html|css|js satu layar: markup, gaya, state + interaksi
    data/               data contoh mengikuti contract (selalu rekaan)
docs/
  tokens.html           dibangkitkan dari tokens/
  komponen.html, pola.html
  tiket/<KODE>.html     halaman handover
  tickets/<KODE>/       dokumen kerja: validasi.md, riset.md, rencana.md, konsep.md, desain.md, img/
  design/kaidah/        delapan berkas rujukan kaidah
  design/riset/         temuan riset lintas tiket
  rilis/                catatan rilis token dan komponen
tools/                  alat (lihat di bawah)
.github/workflows/      periksa.yml (tiap PR), terbit.yml (GitHub Pages)
```

## Lima aturan bentuk

1. **Setiap state punya alamat**: `<layar>.html?state=kosong`, lalu `memuat`, `berhasil`, `gagal`, `offline`, dan state khas tiket.
2. **State hidup di satu tempat**: satu objek state dan satu fungsi `render` per layar (`prototypes/shared/state.js`). Interaksi mengubah state, bukan halaman.
3. **Frame hanya patokan ukuran**, tidak meniru komponen native.
4. **Tanpa framework**. Satu-satunya yang dibangun adalah token.
5. **Prototipe adalah rujukan, bukan kode produksi**. Developer menulis ulang di platformnya.

Ditambah dua aturan penerbitan: **semua tautan relatif** (tidak ada alamat berawalan `/`), dan **data contoh tidak pernah berisi data asli**.

## Alat

| Perintah | Gunanya |
| --- | --- |
| `python3 tools/scaffold.py KODE --judul "..." --layar a,b --platform android` | Kerangka prototipe tiket baru |
| `python3 tools/scaffold.py KODE --tambah-layar c` | Tambah layar |
| `npm run tokens` | Bangun `tokens/` ke `build/`, `prototypes/shared/tokens.css`, `docs/tokens.html` |
| `npm run lint` | `lint-tokens.py` (nilai mentah), `check-links.py` (tautan relatif), `update-index.py --check` |
| `node tools/test-states.cjs [KODE]` | Buka tiap alamat state, cek error, screenshot ke `laporan-uji/states/` |
| `node tools/a11y-check.cjs [KODE]` | Saringan aksesibilitas WCAG 2.2 AA per state |
| `node tools/compare-shots.cjs --mockup DIR --prototipe DIR --out DIR` | Ukur selisih screenshot mockup dan prototipe |
| `node tools/capture.cjs URL --out berkas.png` | Screenshot halaman web yang berjalan |
| `python3 tools/handover.py KODE` | Buat atau perbarui `docs/tiket/<KODE>.html` |
| `python3 tools/states.py KODE --base URL --format md` | Daftar alamat tiap state |
| `python3 tools/update-index.py` | Perbarui daftar di beranda dan di tiap tiket |

Prasyarat: Python 3, Node 20+. `npm install` hanya perlu untuk membangun token dan menjalankan uji (`npx playwright install chromium` sekali).

## Menyalakan GitHub Pages (sekali, oleh manusia)

1. Merge kerangka ini ke branch utama; workflow **Terbit** membuat branch `gh-pages`.
2. Settings → Pages → Source **Deploy from a branch** → `gh-pages`, folder `/ (root)`.
3. **Situs GitHub Pages bersifat publik**, kecuali organisasi memakai GitHub Enterprise Cloud dengan akses Pages privat. Repo privat tidak membuat situsnya privat. Putuskan dulu apakah desain yang belum dirilis boleh terbit.

Agen tidak mengubah pengaturan Pages dan tidak push ke `gh-pages` atau branch utama: agen membuka PR, manusia yang merge, workflow yang menerbitkan.

## Kepemilikan

| Hal | Pemilik |
| --- | --- |
| Persetujuan visual dan pilihan arah konsep | Lead UI/UX: _isi nama_ |
| Berkas rujukan `docs/design/kaidah/` | _isi nama_ |
| Token dan komponen bersama (`tokens/`, `prototypes/shared/`) | _isi nama_; perubahan lewat tiket, agen bertanya dulu |

`prototypes/CONTOH-1/` adalah tiket contoh. Hapus foldernya, `docs/tiket/CONTOH-1.html`, dan `docs/tickets/CONTOH-1/` setelah tiket pertama selesai, lalu jalankan `python3 tools/update-index.py`.
