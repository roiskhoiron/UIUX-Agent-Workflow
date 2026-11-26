#!/usr/bin/env python3
"""Buat kerangka prototipe satu tiket di prototypes/<KODE>/ dari tools/templat/, lalu perbarui daftar.

Pakai:
  scaffold.py KODE --judul "Judul tiket" --layar masuk,daftar [--platform android|ios|web]
              [--lebar N --tinggi N] [--state kosong,memuat,berhasil,gagal,offline]
  scaffold.py KODE --tambah-layar profil        tambah layar ke tiket yang sudah ada

Ukuran frame default: android 360x800, ios 393x852, web 1440x900 (ganti sesuai memory project).
Berkas yang sudah ada tidak pernah ditimpa. Kerangka halaman handover docs/tiket/<KODE>.html ikut dibuat
(bagian bertanda ISI ditulis saat handover).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import tiket  # noqa: E402

TPL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templat")


def isi(nama, ganti):
    with open(os.path.join(TPL, nama), encoding="utf-8") as f:
        s = f.read()
    for k, v in ganti.items():
        s = s.replace("{{" + k + "}}", str(v))
    return s


def tulis_baru(path, text):
    if os.path.exists(path):
        print(f"  lewati (sudah ada): {os.path.relpath(path, tiket.ROOT)}")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"  buat: {os.path.relpath(path, tiket.ROOT)}")


def judul_dari(id_):
    return id_.replace("-", " ").capitalize()


def buat_layar(folder, t, layar):
    g = {
        "KODE": t["kode"], "JUDUL_TIKET": t["judul"], "PLATFORM": t["platform"],
        "LEBAR": t["frame"]["lebar"], "TINGGI": t["frame"]["tinggi"],
        "LAYAR": layar["id"], "JUDUL_LAYAR": layar["judul"],
        "STATES_JS": ", ".join("'" + s + "'" for s in layar["state"]),
        "STATE_AWAL": layar["state"][0],
    }
    for ext in ("html", "css", "js"):
        tulis_baru(os.path.join(folder, f"{layar['id']}.{ext}"), isi(f"layar.{ext}", g))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kode")
    ap.add_argument("--judul")
    ap.add_argument("--layar", help="id layar dipisah koma, mis. masuk,daftar-pesanan")
    ap.add_argument("--tambah-layar")
    ap.add_argument("--platform", choices=sorted(tiket.FRAME), default="android")
    ap.add_argument("--lebar", type=int)
    ap.add_argument("--tinggi", type=int)
    ap.add_argument("--state", default=",".join(tiket.STATE_BAKU))
    a = ap.parse_args()

    if not tiket.KODE_RX.match(a.kode):
        ap.error("KODE harus berbentuk HURUF-ANGKA, mis. UX-12 atau GH-42")
    states = [s for s in a.state.split(",") if s]
    for s in states:
        if not tiket.NAMA_RX.match(s):
            ap.error(f"nama state '{s}' harus huruf kecil, angka, tanda hubung")
    folder = os.path.join(tiket.PROTO, a.kode)
    manifest = os.path.join(folder, "tiket.json")

    if a.tambah_layar:
        if not os.path.isfile(manifest):
            ap.error(f"prototypes/{a.kode}/tiket.json belum ada; buat tiketnya dulu dengan --judul dan --layar")
        with open(manifest, encoding="utf-8") as f:
            t = json.load(f)
        ids = [i for i in a.tambah_layar.split(",") if i]
        baru = [i for i in ids if i not in {l["id"] for l in t["layar"]}]
        for i in baru:
            if not tiket.NAMA_RX.match(i):
                ap.error(f"id layar '{i}' harus huruf kecil, angka, tanda hubung")
            t["layar"].append({"id": i, "judul": judul_dari(i), "state": states})
    else:
        if os.path.isfile(manifest):
            ap.error(f"prototypes/{a.kode}/ sudah ada; pakai --tambah-layar untuk menambah layar")
        if not a.judul or not a.layar:
            ap.error("--judul dan --layar wajib untuk tiket baru")
        ids = [i for i in a.layar.split(",") if i]
        for i in ids:
            if not tiket.NAMA_RX.match(i):
                ap.error(f"id layar '{i}' harus huruf kecil, angka, tanda hubung")
        if "index" in ids:
            ap.error("'index' dipakai halaman daftar layar; pilih id lain")
        w, h = tiket.FRAME[a.platform]
        t = {
            "kode": a.kode, "judul": a.judul, "platform": a.platform,
            "frame": {"lebar": a.lebar or w, "tinggi": a.tinggi or h},
            "layar": [{"id": i, "judul": judul_dari(i), "state": states} for i in ids],
        }

    print(f"scaffold {a.kode}:")
    os.makedirs(folder, exist_ok=True)
    for l in t["layar"]:
        buat_layar(folder, t, l)
    g = {"KODE": t["kode"], "JUDUL_TIKET": t["judul"], "PLATFORM": t["platform"],
         "LEBAR": t["frame"]["lebar"], "TINGGI": t["frame"]["tinggi"]}
    tulis_baru(os.path.join(folder, "index.html"), isi("index.html", g))
    tulis_baru(os.path.join(folder, "data", "contoh.js"), isi("contoh.js", g))
    with open(manifest, "w", encoding="utf-8") as f:
        json.dump(t, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"  tulis: prototypes/{a.kode}/tiket.json")
    # handover.py membuat/memperbarui docs/tiket/<KODE>.html lalu menjalankan update-index.py,
    # supaya tautan ke halaman handover tidak pernah putus (CI memeriksa tautan di tiap PR).
    os.execv(sys.executable, [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "handover.py"), t["kode"]])


if __name__ == "__main__":
    main()
