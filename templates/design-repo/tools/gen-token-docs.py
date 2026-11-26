#!/usr/bin/env python3
"""Bangkitkan docs/tokens.html dari tokens/*.json (format DTCG): nilai, contoh, dan nama token di tiap platform.

Nama mengikuti Style Dictionary: CSS --kebab-case, Android snake_case, iOS camelCase (Tokens.<nama>).
Dipanggil oleh `npm run tokens`; boleh dijalankan sendiri: python3 tools/gen-token-docs.py [--check]
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tokens")
OUT = os.path.join(ROOT, "docs", "tokens.html")
e = html.escape


def muat():
    """-> {path tuple: {value, type, description}} dengan $type diwarisi dari grup."""
    flat = {}

    def jalan(node, path, tipe):
        tipe = node.get("$type", tipe)
        if "$value" in node:
            flat[path] = {"value": node["$value"], "type": tipe, "description": node.get("$description", "")}
            return
        for k, v in node.items():
            if not k.startswith("$") and isinstance(v, dict):
                jalan(v, path + (k,), tipe)

    for name in sorted(os.listdir(SRC)):
        if name.endswith(".json"):
            with open(os.path.join(SRC, name), encoding="utf-8") as f:
                jalan(json.load(f), (), None)
    return flat


def urai(flat, value, seen=()):
    """Ikuti alias {a.b.c} sampai nilai akhir."""
    if isinstance(value, str):
        m = re.fullmatch(r"\{([^}]+)\}", value)
        if m:
            key = tuple(m.group(1).split("."))
            if key in seen or key not in flat:
                raise ValueError(f"alias tidak bisa diurai: {value}")
            return urai(flat, flat[key]["value"], seen + (key,))
    return value


def tampil(value, tipe):
    if tipe == "cubicBezier" and isinstance(value, list):
        return "cubic-bezier(" + ", ".join(str(v) for v in value) + ")"
    if isinstance(value, list):
        return ", ".join(str(v) for v in value)
    return str(value)


def camel(path):
    parts = [p for seg in path for p in re.split(r"[-_]", seg) if p]
    return parts[0] + "".join(p[:1].upper() + p[1:] for p in parts[1:])


def contoh(path, nilai, tipe):
    var = "var(--" + "-".join(path) + ")"
    if tipe == "color":
        return f'<span class="contoh contoh--warna" style="background: {var}"></span>'
    if tipe == "dimension" and path[0] in ("space", "size"):
        return f'<span class="contoh contoh--ukuran" style="width: {var}"></span>'
    if tipe == "dimension" and path[0] == "radius":
        return f'<span class="contoh contoh--sudut" style="border-radius: {var}"></span>'
    if tipe == "dimension" and path[:2] == ("font", "size"):
        return f'<span style="font-size: {var}">Aa</span>'
    return ""


def bangun():
    flat = muat()
    grup = {}
    for path, t in flat.items():
        grup.setdefault(path[0], []).append((path, t))
    bagian = []
    for nama in sorted(grup):
        rows = []
        for path, t in grup[nama]:
            akhir = tampil(urai(flat, t["value"]), t["type"])
            alias = t["value"] if isinstance(t["value"], str) and t["value"].startswith("{") else ""
            android = "_".join(path).replace("-", "_") if t["type"] in ("color", "dimension", "duration", "fontWeight") else "tidak dibangun"
            ios = "Tokens." + camel(path) if t["type"] in ("color", "dimension", "duration", "fontWeight", "number") else "tidak dibangun"
            ket = e(t["description"])
            if alias:
                ket = (ket + " · " if ket else "") + "alias " + e(alias)
            rows.append(
                f'          <tr><td>{contoh(path, akhir, t["type"])}</td><td><code>{e(".".join(path))}</code></td>'
                f'<td><code>{e(akhir)}</code></td><td><code>--{e("-".join(path))}</code></td>'
                f'<td><code>{e(android)}</code></td><td><code>{e(ios)}</code></td><td>{ket}</td></tr>'
            )
        bagian.append(
            f'    <section>\n      <h2 id="{e(nama)}">{e(nama)}</h2>\n      <div class="dok__gulir"><table>\n'
            '        <thead><tr><th scope="col">Contoh</th><th scope="col">Token</th><th scope="col">Nilai</th>'
            '<th scope="col">CSS</th><th scope="col">Android</th><th scope="col">iOS</th><th scope="col">Keterangan</th></tr></thead>\n'
            "        <tbody>\n" + "\n".join(rows) + "\n        </tbody>\n      </table></div>\n    </section>"
        )
    nav = " · ".join(f'<a href="#{e(n)}">{e(n)}</a>' for n in sorted(grup))
    return f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Token</title>
  <link rel="stylesheet" href="../prototypes/shared/tokens.css">
  <link rel="stylesheet" href="docs.css">
</head>
<body class="dok">
  <!-- Dibangkitkan tools/gen-token-docs.py dari tokens/. Jangan disunting langsung. -->
  <header class="dok__kepala">
    <a href="../index.html">← Beranda</a>
    <h1>Token</h1>
    <p class="teks-redup">Sumber: <code>tokens/</code> (format DTCG). Hasil bangun: <code>build/css</code>, <code>build/android</code>, <code>build/ios</code>. {len(flat)} token · {nav}</p>
  </header>
  <main class="dok__isi">
{chr(10).join(bagian)}
  </main>
</body>
</html>
"""


def main(argv):
    try:
        baru = bangun()
    except ValueError as err:
        print(f"gen-token-docs: {err}", file=sys.stderr)
        return 2
    lama = open(OUT, encoding="utf-8").read() if os.path.isfile(OUT) else ""
    if "--check" in argv:
        if baru != lama:
            print("gen-token-docs: docs/tokens.html belum mutakhir -> npm run tokens")
            return 1
        print("gen-token-docs: mutakhir")
        return 0
    if baru != lama:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", encoding="utf-8") as f:
            f.write(baru)
    print("gen-token-docs: docs/tokens.html " + ("diperbarui" if baru != lama else "sudah mutakhir"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
