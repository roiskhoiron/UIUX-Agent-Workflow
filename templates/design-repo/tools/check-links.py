#!/usr/bin/env python3
"""Periksa tautan di berkas HTML: semua harus relatif dan menunjuk berkas yang ada.

Alamat yang diawali garis miring rusak di GitHub Pages (situs berada di /<repo>/) dan di preview/<KODE>/.
Pakai: check-links.py [PATH...]   (default: seluruh repo). Keluar 1 bila ada temuan.
"""
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"node_modules", ".git", "preview", "templat"}
ATTRS = {"href", "src", "action", "poster", "data"}
EXTERNAL = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ATTRS and v:
                self.found.append((self.getpos()[0], tag, k, v.strip()))


def check_file(path):
    rel = os.path.relpath(path, ROOT)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    p = Links()
    p.feed(text)
    out = []
    for line, tag, attr, url in p.found:
        if url.startswith("#") or EXTERNAL.match(url):
            continue
        if url.startswith("/"):
            out.append(f"{rel}:{line}: <{tag} {attr}=\"{url}\"> diawali garis miring -> tulis relatif")
            continue
        target = unquote(urlsplit(url).path)
        if not target:
            continue  # hanya ?query atau #hash
        full = os.path.normpath(os.path.join(os.path.dirname(path), target))
        if not full.startswith(ROOT + os.sep) and full != ROOT:
            out.append(f"{rel}:{line}: <{tag} {attr}=\"{url}\"> keluar dari repo")
        elif not os.path.exists(full):
            out.append(f"{rel}:{line}: <{tag} {attr}=\"{url}\"> berkas tidak ada")
        elif os.path.isdir(full) and not os.path.exists(os.path.join(full, "index.html")):
            out.append(f"{rel}:{line}: <{tag} {attr}=\"{url}\"> folder tanpa index.html")
    return out


def main(argv):
    targets = [os.path.abspath(t) for t in argv] or [ROOT]
    problems = []
    for t in targets:
        if os.path.isfile(t):
            problems += check_file(t)
            continue
        for base, dirs, files in os.walk(t):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for name in sorted(files):
                if name.endswith(".html"):
                    problems += check_file(os.path.join(base, name))
    for p in problems:
        print(p)
    if problems:
        print(f"\n{len(problems)} tautan bermasalah.")
        return 1
    print("check-links: bersih")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
