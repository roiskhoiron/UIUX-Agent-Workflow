#!/usr/bin/env python3
"""Cari nilai warna atau ukuran mentah di CSS prototipe. Prototipe hanya boleh memakai token.

Pakai: lint-tokens.py [PATH...]   (default: prototypes/ dan docs/)
Diperiksa: berkas .css dan blok <style> di .html. Dilewati: prototypes/shared/tokens.css.
Diabaikan per baris dengan komentar: /* lint-tokens: boleh */
Keluar 1 bila ada temuan.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_FILES = {os.path.join("prototypes", "shared", "tokens.css")}
SKIP_DIRS = {"node_modules", ".git", "build", "preview"}
NAMED = (
    "white|black|red|green|blue|yellow|orange|purple|pink|gray|grey|silver|maroon|navy|teal|aqua|lime|olive|fuchsia"
)
RULES = [
    ("warna hex", re.compile(r"#[0-9a-fA-F]{3,8}\b")),
    ("fungsi warna", re.compile(r"\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(")),
    ("nama warna", re.compile(r"(?<![\w-])(?:%s)(?![\w-])" % NAMED)),
    ("ukuran mentah", re.compile(r"(?<![\w.-])-?(?:\d*\.)?\d+(?:px|rem|em|pt|ms|s)\b")),
]
ZERO = re.compile(r"^-?0(?:\.0+)?(?:px|rem|em|pt|ms|s)$")


def strip_noise(text):
    """Buang komentar, string, dan url() tetapi pertahankan jumlah baris."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    text = re.sub(r"/\*.*?\*/", blank, text, flags=re.S)
    text = re.sub(r"url\([^)]*\)", blank, text)
    text = re.sub(r"\"[^\"\n]*\"|'[^'\n]*'", blank, text)
    return text


def lint_css(text, rel, offset=0):
    findings = []
    raw_lines = text.split("\n")
    clean_lines = strip_noise(text).split("\n")
    for i, line in enumerate(clean_lines):
        if "lint-tokens: boleh" in raw_lines[i]:
            continue
        stripped = line.strip()
        if stripped.startswith("@media") or stripped.startswith("@container") or stripped.startswith("@supports"):
            continue
        # hanya nilai deklarasi: selector seperti a.red atau #id tidak diperiksa
        for m in re.finditer(r"(?:^|[;{])\s*(--[\w-]+|[a-zA-Z-]+)\s*:([^;{}]*)", line):
            prop, value = m.group(1), m.group(2)
            for label, rx in RULES:
                for hit in rx.finditer(value):
                    tok = hit.group(0)
                    if label == "ukuran mentah" and ZERO.match(tok):
                        continue
                    findings.append((rel, offset + i + 1, label, tok.rstrip("("), prop))
    return findings


def lint_file(path):
    rel = os.path.relpath(path, ROOT)
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if path.endswith(".css"):
        return lint_css(text, rel)
    out = []
    for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, flags=re.S | re.I):
        out += lint_css(m.group(1), rel, text[: m.start(1)].count("\n"))
    return out


def walk(target):
    if os.path.isfile(target):
        yield target
        return
    for base, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(files):
            if name.endswith((".css", ".html")):
                yield os.path.join(base, name)


def main(argv):
    targets = argv or [os.path.join(ROOT, "prototypes"), os.path.join(ROOT, "docs")]
    findings = []
    for t in targets:
        t = os.path.abspath(t)
        for path in walk(t):
            if os.path.relpath(path, ROOT) in SKIP_FILES:
                continue
            findings += lint_file(path)
    for rel, line, label, tok, prop in findings:
        print(f"{rel}:{line}: {label} '{tok}' di '{prop}' -> pakai var(--token)")
    if findings:
        print(f"\n{len(findings)} nilai mentah. Token yang belum ada = berhenti dan tanya, bukan menulis nilai langsung.")
        return 1
    print("lint-tokens: bersih")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
