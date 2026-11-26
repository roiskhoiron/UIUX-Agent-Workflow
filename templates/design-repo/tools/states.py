#!/usr/bin/env python3
"""Daftar alamat tiap state sebuah tiket, untuk komentar tiket, PR/MR, dan halaman handover.

Pakai: states.py KODE [--base URL] [--format teks|md|json]
  --base   awalan alamat, mis. https://<org>.github.io/<repo>/ atau .../preview/<KODE>/
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import tiket  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kode")
    ap.add_argument("--base", default="")
    ap.add_argument("--format", choices=["teks", "md", "json"], default="teks")
    a = ap.parse_args()
    try:
        t = tiket.baca(a.kode)
    except (OSError, ValueError) as e:
        print(f"states.py: {e}", file=sys.stderr)
        return 2
    base = a.base if not a.base or a.base.endswith("/") else a.base + "/"
    rows = [(l, s, base + u) for l, s, u in tiket.alamat_state(t)]
    if a.format == "json":
        print(json.dumps([{"layar": l, "state": s, "alamat": u} for l, s, u in rows], indent=2))
    elif a.format == "md":
        print("| Layar | State | Alamat |\n|---|---|---|")
        for l, s, u in rows:
            print(f"| {l} | {s} | {u} |")
    else:
        for _, _, u in rows:
            print(u)
    return 0


if __name__ == "__main__":
    sys.exit(main())
