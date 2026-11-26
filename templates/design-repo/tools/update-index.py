#!/usr/bin/env python3
"""Bangkitkan ulang daftar tiket di index.html (beranda) dan daftar layar di prototypes/<KODE>/index.html
dari prototypes/*/tiket.json. Isi di antara penanda <!-- daftar:mulai --> dan <!-- daftar:selesai --> ditimpa.

Pakai: update-index.py [--check]    --check: keluar 1 bila ada berkas yang belum mutakhir (untuk CI)
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import tiket  # noqa: E402

MARK = re.compile(r"(<!-- daftar:mulai -->).*?(<!-- daftar:selesai -->)", re.S)
e = html.escape


def beranda(tikets):
    if not tikets:
        return '\n      <p class="teks-redup">Belum ada tiket. Buat dengan <code>python3 tools/scaffold.py KODE ...</code></p>\n      '
    rows = []
    for t in tikets:
        k = t["kode"]
        n_state = sum(len(l["state"]) for l in t["layar"])
        handover = f'<a href="docs/tiket/{k}.html">Handover</a>' if os.path.isfile(
            os.path.join(tiket.ROOT, "docs", "tiket", k + ".html")) else '<span class="teks-redup">belum ada</span>'
        rows.append(
            f'        <tr><th scope="row"><a href="prototypes/{k}/index.html">{e(k)}</a></th>'
            f'<td>{e(t["judul"])}</td><td>{e(t["platform"])} {t["frame"]["lebar"]} × {t["frame"]["tinggi"]}</td>'
            f'<td>{len(t["layar"])} layar, {n_state} state</td><td>{handover}</td></tr>'
        )
    return (
        '\n      <table>\n        <thead><tr><th scope="col">Tiket</th><th scope="col">Judul</th>'
        '<th scope="col">Platform</th><th scope="col">Isi</th><th scope="col">Dokumen</th></tr></thead>\n        <tbody>\n'
        + "\n".join(rows) + "\n        </tbody>\n      </table>\n      "
    )


def daftar_layar(t):
    out = ["\n"]
    for l in t["layar"]:
        links = " ".join(
            f'<li><a href="{l["id"]}.html?state={s}">{e(s)}</a></li>' for s in l["state"]
        )
        out.append(
            f'      <section class="kartu">\n        <h2 class="teks-subjudul"><a href="{l["id"]}.html">{e(l["judul"])}</a></h2>\n'
            f'        <ul class="daftar-state">{links}</ul>\n      </section>\n'
        )
    out.append("      ")
    return "".join(out)


def tulis(path, isi_baru, check, basi):
    with open(path, encoding="utf-8") as f:
        lama = f.read()
    if not MARK.search(lama):
        print(f"update-index: penanda daftar tidak ada di {os.path.relpath(path, tiket.ROOT)}", file=sys.stderr)
        basi.append(path)
        return
    baru = MARK.sub(lambda m: m.group(1) + isi_baru + m.group(2), lama)
    if baru != lama:
        basi.append(path)
        if not check:
            with open(path, "w", encoding="utf-8") as f:
                f.write(baru)


def main(argv):
    check = "--check" in argv
    basi = []
    try:
        tikets = [tiket.baca(k) for k in tiket.semua_kode()]
    except ValueError as err:
        print(f"update-index: {err}", file=sys.stderr)
        return 2
    tulis(os.path.join(tiket.ROOT, "index.html"), beranda(tikets), check, basi)
    for t in tikets:
        p = os.path.join(tiket.PROTO, t["kode"], "index.html")
        if os.path.isfile(p):
            tulis(p, daftar_layar(t), check, basi)
        else:
            print(f"update-index: prototypes/{t['kode']}/index.html tidak ada", file=sys.stderr)
            basi.append(p)
    rel = [os.path.relpath(p, tiket.ROOT) for p in basi]
    if check and rel:
        print("update-index: belum mutakhir -> jalankan python3 tools/update-index.py\n  " + "\n  ".join(rel))
        return 1
    print("update-index: " + ("diperbarui: " + ", ".join(rel) if rel else "sudah mutakhir"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
