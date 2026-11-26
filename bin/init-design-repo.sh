#!/usr/bin/env bash
# Usage: init-design-repo.sh <folder repo prototipe> [--update-tools]
# Salin kerangka repo prototipe (templates/design-repo) ke folder itu. Berkas yang sudah ada TIDAK ditimpa.
#   --update-tools   hanya perbarui tools/ dan prototypes/shared/state.js dari kerangka (menimpa); berkas lain tidak disentuh.
# Tidak menjalankan git: commit, push, dan pengaturan GitHub Pages dikerjakan lewat PR dan manusia.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd -P)"
src="$here/../templates/design-repo"
dst=''; update=0
for a in "$@"; do
  case $a in
    --update-tools) update=1;;
    -h|--help) sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    -*) echo "init-design-repo: argumen tidak dikenal: $a" >&2; exit 2;;
    *) dst=$a;;
  esac
done
[ -n "$dst" ] || { echo "usage: init-design-repo.sh <folder> [--update-tools]" >&2; exit 2; }
[ -d "$src" ] || { echo "init-design-repo: kerangka tidak ditemukan di $src" >&2; exit 2; }
# tolak tujuan di dalam repo workflow SEBELUM membuat folder apa pun
repo="$(cd "$here/.." && pwd -P)"
abs=$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$dst") || exit 2
case "$abs/" in "$repo"/*) echo "init-design-repo: tujuan tidak boleh di dalam repo workflow" >&2; exit 2;; esac
mkdir -p "$dst"
dst="$(cd "$dst" && pwd -P)"

n_new=0; n_skip=0; n_upd=0
while IFS= read -r -d '' f; do
  rel=${f#"$src"/}
  case $rel in node_modules/*|laporan-uji/*|preview/*) continue;; esac
  if [ "$update" = 1 ]; then
    case $rel in tools/*|prototypes/shared/state.js) ;; *) continue;; esac
    mkdir -p "$dst/$(dirname "$rel")"
    if ! cmp -s "$f" "$dst/$rel" 2>/dev/null; then cp -p "$f" "$dst/$rel"; n_upd=$((n_upd + 1)); echo "  perbarui: $rel"; fi
    continue
  fi
  if [ -e "$dst/$rel" ]; then n_skip=$((n_skip + 1)); continue; fi
  mkdir -p "$dst/$(dirname "$rel")"
  cp -p "$f" "$dst/$rel"; n_new=$((n_new + 1))
done < <(find "$src" -type f -print0 | sort -z)

if [ "$update" = 1 ]; then
  echo "init-design-repo: $n_upd berkas alat diperbarui di $dst"
else
  echo "init-design-repo: $n_new berkas dibuat, $n_skip dilewati (sudah ada) di $dst"
  echo "Berikutnya: commit di branch, buka PR, lalu manusia menyalakan GitHub Pages (README.md -> Menyalakan GitHub Pages)."
fi
