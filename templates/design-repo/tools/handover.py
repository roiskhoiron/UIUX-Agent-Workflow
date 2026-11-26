#!/usr/bin/env python3
"""Buat atau perbarui halaman handover docs/tiket/<KODE>.html dari tools/templat/handover.html.

Halaman baru dibuat dari templat (bagian bertanda ISI ditulis agen). Pada halaman yang sudah ada,
hanya dua bagian yang ditimpa: tabel state di antara <!-- state:mulai --> dan <!-- state:selesai --> (dari tiket.json;
kolom "Kapan muncul" yang sudah diisi dipertahankan) dan daftar dokumen kerja di antara <!-- dokumen:mulai --> dan
<!-- dokumen:selesai --> (dari berkas yang ada di docs/tickets/<KODE>/).

Pakai: handover.py KODE
"""
import html
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import tiket  # noqa: E402

MARK = re.compile(r"(<!-- state:mulai -->\n).*?(<!-- state:selesai -->)", re.S)
DOK = re.compile(r"(<!-- dokumen:mulai -->\n).*?(<!-- dokumen:selesai -->)", re.S)
LABEL = [
    ("validasi.md", "Laporan validasi"), ("riset.md", "Hasil riset"), ("rencana.md", "Alur pengguna dan rencana desain"),
    ("konsep.md", "Arah konsep dan kritiknya"), ("desain.md", "Laporan evaluasi"), ("metrik.md", "Ukuran keberhasilan"),
    ("README.md", "Tautan dokumen di platform lain"),
]
ROW = re.compile(r'data-kunci="([^"]+)".*?<td>(.*?)</td></tr>', re.S)


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    kode = argv[0]
    try:
        t = tiket.baca(kode)
    except (OSError, ValueError) as e:
        print(f"handover.py: {e}", file=sys.stderr)
        return 2
    out = os.path.join(tiket.ROOT, "docs", "tiket", kode + ".html")
    if os.path.isfile(out):
        with open(out, encoding="utf-8") as f:
            page = f.read()
        aksi = "perbarui"
    else:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "templat", "handover.html"), encoding="utf-8") as f:
            page = f.read()
        for k, v in {"KODE": kode, "JUDUL_TIKET": html.escape(t["judul"]), "PLATFORM": t["platform"],
                     "LEBAR": t["frame"]["lebar"], "TINGGI": t["frame"]["tinggi"]}.items():
            page = page.replace("{{" + k + "}}", str(v))
        aksi = "buat"
    m = MARK.search(page)
    if not m:
        print(f"handover.py: penanda state tidak ada di docs/tiket/{kode}.html", file=sys.stderr)
        return 2
    lama = dict(ROW.findall(m.group(0)))
    judul = {l["id"]: l["judul"] for l in t["layar"]}
    rows = []
    for layar, state, _ in tiket.alamat_state(t):
        kunci = f"{layar}/{state}"
        kapan = lama.get(kunci, "ISI")
        rows.append(
            f'          <tr data-kunci="{kunci}"><td>{html.escape(judul[layar])}</td>'
            f'<td><a href="../../prototypes/{kode}/{layar}.html?state={state}">{state}</a></td><td>{kapan}</td></tr>\n'
        )
    page = MARK.sub(lambda mm: mm.group(1) + "".join(rows) + mm.group(2), page)
    folder = os.path.join(tiket.ROOT, "docs", "tickets", kode)
    ada = set(os.listdir(folder)) if os.path.isdir(folder) else set()
    butir = [f'        <li><a href="../tickets/{kode}/{f}">{label}</a></li>\n' for f, label in LABEL if f in ada]
    butir += [f'        <li><a href="../tickets/{kode}/{f}">{html.escape(f)}</a></li>\n'
              for f in sorted(ada) if f.endswith(".md") and f not in dict(LABEL)]
    if not butir:
        butir = ['        <li class="teks-redup">Belum ada dokumen kerja di repo.</li>\n']
    if DOK.search(page):
        page = DOK.sub(lambda mm: mm.group(1) + "".join(butir) + mm.group(2), page)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"handover.py: {aksi} docs/tiket/{kode}.html ({len(rows)} state)")
    sisa = page.count("ISI")
    if sisa:
        print(f"  {sisa} bagian masih bertanda ISI")
    os.execv(sys.executable, [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "update-index.py")])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
