# Sistem desain

> Berkas rujukan kaidah. Draf awal dari kerangka workflow; pemilik dan perawatnya ditetapkan tim (lihat README repo ini).
> Tingkat bukti rujukan di sini: **Sedang** (studi terbit dan pedoman resmi). Ini bukan bukti tentang pengguna aplikasi kita.
> Aturan pakai: setiap keputusan desain dan temuan evaluasi menyebut kaidah beserta nomor atau namanya.

Dipakai oleh: `check-design-system`, `build-tokens`.

| Rujukan | Isi | Alamat |
|---|---|---|
| Atomic Design (Brad Frost) | Atom, molekul, organisme, templat, halaman | https://atomicdesign.bradfrost.com/ |
| Design Tokens Community Group | Format token `$value` dan `$type` | https://www.designtokens.org/ |
| Style Dictionary | Membangun token menjadi berkas tiap platform | https://styledictionary.com/ |

## Padanan di repo ini
| Atomic design | Di repo |
|---|---|
| Token (di bawah atom) | `tokens/*.json` |
| Atom dan molekul | `prototypes/shared/components.css` (tombol, kolom isian, pesan) |
| Organisme dan templat | Layar di `prototypes/<KODE>/` |
| Halaman | Tiap state: `<layar>.html?state=<nama>` |

## Empat aturan token
1. **Satu format.** DTCG dengan `$value` dan `$type`, tidak dicampur format lain.
2. **Prototipe hanya memakai token.** Nilai warna atau ukuran mentah di CSS adalah temuan `tools/lint-tokens.py`.
3. **Token baru lewat tiket.** Menambah atau mengubah token termasuk tindakan yang berhenti dan bertanya.
4. **Git adalah acuan.** Folder `tokens/` menjadi sumber; variabel di platform desain disinkronkan dari sana.

## Dua lapis token
| Lapis | Contoh | Dipakai di CSS prototipe? |
|---|---|---|
| Dasar | `color.base.blue.600`, `space.4` | Ukuran: ya. Warna dasar: tidak, pakai semantik |
| Semantik | `color.action.primary`, `color.text.muted` | Ya |

Token semantik menunjuk token dasar lewat alias `{color.base.blue.600}`. Mengganti tema cukup mengubah alias.

## Kapan komponen masuk `shared/`
Dipakai minimal dua tiket, punya semua state (biasa, ditekan, fokus, nonaktif, memuat bila relevan), lulus `a11y-check`, dan tercatat di `docs/komponen.html`. Sebelum itu komponen tinggal di CSS layar tiketnya.
