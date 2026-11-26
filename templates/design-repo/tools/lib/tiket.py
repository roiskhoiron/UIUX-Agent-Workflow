"""Baca prototypes/<KODE>/tiket.json. Dipakai scaffold.py, update-index.py, dan states.py."""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROTO = os.path.join(ROOT, "prototypes")
KODE_RX = re.compile(r"^[A-Za-z][A-Za-z0-9]*-[0-9]+$")
NAMA_RX = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRAME = {"android": (360, 800), "ios": (393, 852), "web": (1440, 900)}
STATE_BAKU = ["kosong", "memuat", "berhasil", "gagal", "offline"]


def semua_kode():
    if not os.path.isdir(PROTO):
        return []
    out = [d for d in os.listdir(PROTO) if os.path.isfile(os.path.join(PROTO, d, "tiket.json"))]
    return sorted(out, key=lambda k: (k.rsplit("-", 1)[0], int(k.rsplit("-", 1)[1]) if k.rsplit("-", 1)[1].isdigit() else 0))


def baca(kode):
    path = os.path.join(PROTO, kode, "tiket.json")
    with open(path, encoding="utf-8") as f:
        t = json.load(f)
    periksa(t, kode)
    return t


def periksa(t, kode):
    def salah(msg):
        raise ValueError(f"prototypes/{kode}/tiket.json: {msg}")
    if t.get("kode") != kode:
        salah(f"kode '{t.get('kode')}' tidak sama dengan nama folder")
    if not t.get("judul"):
        salah("judul kosong")
    if t.get("platform") not in FRAME:
        salah(f"platform harus salah satu dari {sorted(FRAME)}")
    fr = t.get("frame") or {}
    if not (isinstance(fr.get("lebar"), int) and isinstance(fr.get("tinggi"), int)):
        salah("frame.lebar dan frame.tinggi harus bilangan bulat")
    if not t.get("layar"):
        salah("layar kosong")
    for l in t["layar"]:
        if not NAMA_RX.match(l.get("id", "")):
            salah(f"id layar '{l.get('id')}' harus huruf kecil, angka, tanda hubung")
        if not l.get("judul"):
            salah(f"layar {l['id']}: judul kosong")
        if not l.get("state"):
            salah(f"layar {l['id']}: daftar state kosong")
        for s in l["state"]:
            if not NAMA_RX.match(s):
                salah(f"layar {l['id']}: nama state '{s}' harus huruf kecil, angka, tanda hubung")
        if not os.path.isfile(os.path.join(PROTO, kode, l["id"] + ".html")):
            salah(f"layar {l['id']}: berkas {l['id']}.html tidak ada")


def alamat_state(t):
    """[(layar, state, alamat relatif terhadap akar repo)]"""
    return [
        (l["id"], s, f"prototypes/{t['kode']}/{l['id']}.html?state={s}")
        for l in t["layar"]
        for s in l["state"]
    ]
