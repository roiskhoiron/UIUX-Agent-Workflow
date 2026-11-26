#!/usr/bin/env bash
# README + docs/*.md = pintu masuk pemula: setiap perintah, skill, skrip bin/, dan alat tools/ harus disebut.
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
R="$REPO/README.md"
mentioned() { cat "$R" "$REPO"/docs/*.md | grep -qF -- "$1" && echo yes || echo no; }
for l in $(grep -oE '\(docs/[a-z-]+\.md' "$R" | tr -d '(' | sort -u); do
  assert_eq yes "$([ -f "$REPO/$l" ] && echo yes || echo no)" "tautan $l ada"
done
for f in "$REPO"/docs/*.md; do
  assert_eq yes "$(mentioned "docs/$(basename "$f")")" "docs/$(basename "$f") ditautkan dari README"
done
for d in "$REPO"/skills/*/; do
  n=$(basename "$d"); [ "$n" = _shared ] && continue
  assert_eq yes "$(mentioned "/$n")" "perintah /$n di README atau docs"
done
for f in "$REPO"/bin/*; do
  assert_eq yes "$(mentioned "$(basename "$f")")" "skrip $(basename "$f") di README atau docs"
done
for f in "$REPO"/templates/design-repo/tools/*.py "$REPO"/templates/design-repo/tools/*.cjs; do
  assert_eq yes "$(mentioned "$(basename "$f")")" "alat $(basename "$f") di README atau docs"
done
for f in "$REPO"/agents/*.md; do
  n=$(awk 'NR>1&&$0=="---"{exit} index($0,"name: ")==1{print substr($0,7)}' "$f")
  assert_eq yes "$(grep -qiE "$(echo "$n" | sed 's/-/[ -]/g')|$(sed -n 's/^Kamu \*\*\([^*]*\)\*\*.*/\1/p' "$f" | head -1)" "$REPO/docs/tim-agen.md" && echo yes || echo no)" "peran $n di docs/tim-agen.md"
done
[ "$FAILS" -eq 0 ]
