#!/usr/bin/env bash
# Kerangka repo prototipe: alat Python bekerja, kerangka lulus alatnya sendiri, dan (bila Playwright ada) tiap state terbuka.
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
TPL="$REPO/templates/design-repo"
T=$(mktemp -d); T=$(cd "$T" && pwd -P); trap 'rm -rf "$T"' EXIT
D="$T/desain"; bash "$REPO/bin/init-design-repo.sh" "$D" >/dev/null
cd "$D" || exit 1

echo "-- kerangka lulus alatnya sendiri"
assert_exit 0 "lint-tokens bersih" -- python3 tools/lint-tokens.py
assert_exit 0 "check-links bersih" -- python3 tools/check-links.py
assert_exit 0 "update-index mutakhir" -- python3 tools/update-index.py --check
assert_exit 0 "docs/tokens.html cocok dengan tokens/" -- python3 tools/gen-token-docs.py --check
assert_eq yes "$(cmp -s build/css/tokens.css prototypes/shared/tokens.css && echo yes || echo no)" "prototypes/shared/tokens.css = build/css/tokens.css"
n=$(python3 - <<'P'
import json,glob
def count(n): return 1 if "$value" in n else sum(count(v) for k,v in n.items() if isinstance(v,dict))
print(sum(count(json.load(open(f))) for f in glob.glob("tokens/*.json")))
P
)
assert_eq "$n" "$(grep -c '^  --' build/css/tokens.css)" "semua token ($n) terbangun ke CSS"
assert_eq yes "$(grep -q '<dimen name="space_4">16dp</dimen>' build/android/dimens.xml && grep -q '<dimen name="font_size_body">16sp</dimen>' build/android/dimens.xml && echo yes || echo no)" "Android: px → dp, ukuran huruf → sp"
assert_eq yes "$(grep -q '<integer name="motion_duration_base">200</integer>' build/android/integers.xml && echo yes || echo no)" "Android: durasi sebagai integer"
assert_eq yes "$(grep -q 'colorActionPrimary = UIColor' build/ios/Tokens.swift && grep -q 'space4 = CGFloat(16)' build/ios/Tokens.swift && echo yes || echo no)" "iOS: UIColor dan CGFloat"
assert_eq "" "$(grep -rlE 'https?://[^"]*\.(js|css)' --include=*.html . | grep -v node_modules)" "tanpa skrip atau gaya dari luar"
assert_eq "" "$(grep -rlE '<script[^>]+type="module"|import .* from' prototypes)" "prototipe tanpa modul ES"

echo "-- scaffold.py"
assert_exit 0 "tiket baru" -- python3 tools/scaffold.py UX-12 --judul "Daftar pesanan" --layar daftar,rincian-pesanan --platform ios --state kosong,memuat,berhasil,gagal,offline,terkunci
assert_eq 393 "$(jq .frame.lebar prototypes/UX-12/tiket.json)" "frame iOS bawaan 393"
assert_eq 6 "$(jq '.layar[1].state|length' prototypes/UX-12/tiket.json)" "state khas tercatat"
assert_eq yes "$(grep -q -- '--frame-w: 393px; --frame-h: 852px' prototypes/UX-12/daftar.html && echo yes || echo no)" "ukuran frame di markup"
assert_eq yes "$(grep -q "'terkunci'" prototypes/UX-12/rincian-pesanan.js && echo yes || echo no)" "state di <layar>.js sama dengan tiket.json"
assert_eq yes "$(grep -q 'prototypes/UX-12/index.html' index.html && echo yes || echo no)" "beranda memuat tiket baru"
assert_eq yes "$(grep -q 'rincian-pesanan.html?state=terkunci' prototypes/UX-12/index.html && echo yes || echo no)" "daftar state per layar"
assert_exit 2 "tiket yang sudah ada ditolak" -- python3 tools/scaffold.py UX-12 --judul x --layar a
echo "/* gaya user */" >> prototypes/UX-12/daftar.css
assert_exit 0 "tambah layar" -- python3 tools/scaffold.py UX-12 --tambah-layar profil
assert_eq yes "$(grep -q 'gaya user' prototypes/UX-12/daftar.css && echo yes || echo no)" "berkas yang ada tidak ditimpa"
assert_eq 3 "$(jq '.layar|length' prototypes/UX-12/tiket.json)" "layar baru masuk tiket.json"
assert_exit 2 "KODE salah bentuk" -- python3 tools/scaffold.py ux12 --judul x --layar a
assert_exit 2 "id layar salah bentuk" -- python3 tools/scaffold.py UX-13 --judul x --layar "Layar Satu"
assert_exit 2 "layar bernama index ditolak" -- python3 tools/scaffold.py UX-13 --judul x --layar index
assert_exit 0 "tautan tetap bersih setelah scaffold" -- python3 tools/check-links.py
assert_exit 0 "lint tetap bersih setelah scaffold" -- python3 tools/lint-tokens.py

echo "-- states.py dan handover.py"
assert_eq 17 "$(python3 tools/states.py UX-12 | wc -l | tr -d ' ')" "17 alamat state (6 + 6 + 5)"
assert_eq "https://o.github.io/r/preview/UX-12/prototypes/UX-12/daftar.html?state=kosong" "$(python3 tools/states.py UX-12 --base https://o.github.io/r/preview/UX-12 | head -1)" "alamat dengan --base"
assert_exit 2 "tiket tidak ada" -- python3 tools/states.py UX-99
assert_eq yes "$([ -f docs/tiket/UX-12.html ] && echo yes || echo no)" "scaffold ikut membuat kerangka handover"
assert_exit 0 "handover diperbarui" -- python3 tools/handover.py UX-12
assert_eq 17 "$(grep -c 'data-kunci=' docs/tiket/UX-12.html)" "tabel state di handover"
sed -i.bak 's#data-kunci="daftar/gagal"\(.*\)<td>ISI</td></tr>#data-kunci="daftar/gagal"\1<td>Server menolak</td></tr>#' docs/tiket/UX-12.html && rm -f docs/tiket/UX-12.html.bak
python3 tools/handover.py UX-12 >/dev/null
assert_eq yes "$(grep -q 'data-kunci="daftar/gagal".*Server menolak' docs/tiket/UX-12.html && echo yes || echo no)" "isian 'Kapan muncul' dipertahankan saat diperbarui"
assert_eq yes "$(grep -q 'docs/tiket/UX-12.html' index.html && echo yes || echo no)" "beranda menautkan handover"
assert_eq yes "$(grep -q 'Belum ada dokumen kerja' docs/tiket/UX-12.html && echo yes || echo no)" "handover: belum ada dokumen kerja"
mkdir -p docs/tickets/UX-12 && echo "# Validasi" > docs/tickets/UX-12/validasi.md && python3 tools/handover.py UX-12 >/dev/null
assert_eq yes "$(grep -q 'tickets/UX-12/validasi.md">Laporan validasi' docs/tiket/UX-12.html && echo yes || echo no)" "handover: dokumen kerja yang ada ditautkan"
assert_exit 0 "tautan bersih setelah handover" -- python3 tools/check-links.py

echo "-- lint-tokens.py menangkap nilai mentah"
lint() { printf '%s\n' "$2" > "$T/uji.css"; python3 tools/lint-tokens.py "$T/uji.css" >/dev/null 2>&1; assert_eq "$1" $? "[$1] $2"; }
lint 1 '.a { color: #c62828; }'
lint 1 '.a { background: rgb(0 0 0 / 50%); }'
lint 1 '.a { color: white; }'
lint 1 '.a { gap: 16px; }'
lint 1 '.a { margin: 0 auto 1.5rem; }'
lint 1 '.a { transition: opacity 200ms; }'
lint 1 '.a { --lokal: 12px; }'
lint 0 '.a { color: var(--color-text-default); gap: var(--space-4); }'
lint 0 '.a { margin: 0; width: 100%; opacity: 0.5; flex: 1; transform: scale(0.98); line-height: 1.5; }'
lint 0 '.a { color: currentColor; background: transparent; }'
lint 0 '.merah-white { white-space: nowrap; }'
lint 0 '@media (max-width: 600px) { .a { display: none; } }'
lint 0 '.a { max-width: 72rem; } /* lint-tokens: boleh */'
lint 0 '/* color: #fff; gap: 16px */ .a { content: "16px #fff"; }'
printf '<style>\n.a { color: #fff; }\n</style>\n' > "$T/uji.html"
assert_exit 1 "blok <style> di HTML diperiksa" -- python3 tools/lint-tokens.py "$T/uji.html"

echo "-- check-links.py menangkap tautan rusak"
mkdir -p "$T/site"; cp -R tools "$T/site/"; cd "$T/site" || exit 1
link() { printf '<a href="%s">x</a>\n' "$2" > uji.html; python3 tools/check-links.py uji.html >/dev/null 2>&1; assert_eq "$1" $? "[$1] href=$2"; }
echo ok > ada.html; mkdir -p folder kosong; echo ok > folder/index.html
link 1 '/ada.html'
link 1 'tidak-ada.html'
link 1 '../../luar.html'
link 1 'kosong/'
link 0 'ada.html?state=gagal#atas'
link 0 'folder/'
link 0 'https://example.com/x'
link 0 '#atas'
link 0 '?state=kosong'
link 0 'mailto:a@contoh.id'
cd "$D" || exit 1

echo "-- update-index.py --check menangkap daftar basi"
python3 - <<'P'
import json
p="prototypes/UX-12/tiket.json"; t=json.load(open(p)); t["judul"]="Judul baru"; json.dump(t,open(p,"w"))
P
assert_exit 1 "daftar basi → exit 1" -- python3 tools/update-index.py --check
python3 tools/update-index.py >/dev/null
assert_exit 0 "mutakhir setelah dijalankan" -- python3 tools/update-index.py --check
python3 - <<'P'
import json
p="prototypes/UX-12/tiket.json"; t=json.load(open(p)); t["layar"].append({"id":"hantu","judul":"Hantu","state":["kosong"]}); json.dump(t,open(p,"w"))
P
assert_exit 2 "layar tanpa berkas → tiket.json ditolak" -- python3 tools/update-index.py --check
git -C "$D" init -q 2>/dev/null

echo "-- Playwright (dilewati bila tidak ada)"
if node -e "require('playwright')" 2>/dev/null && node -e "require('playwright').chromium.launch().then(b=>b.close()).catch(()=>process.exit(1))" 2>/dev/null; then
  python3 - <<'P'
import json
p="prototypes/UX-12/tiket.json"; t=json.load(open(p)); t["layar"]=[l for l in t["layar"] if l["id"]!="hantu"]; json.dump(t,open(p,"w"))
P
  assert_exit 0 "test-states: tiket contoh dan kerangka baru lulus" -- node tools/test-states.cjs --out "$T/shots"
  assert_eq 22 "$(find "$T/shots" -name '*.png' | wc -l | tr -d ' ')" "screenshot tiap state (5 + 17)"
  assert_exit 0 "a11y-check: tiket contoh tanpa temuan" -- node tools/a11y-check.cjs CONTOH-1 --out "$T/a11y"
  node tools/test-states.cjs CONTOH-1 --datar --out "$T/datar" >/dev/null 2>&1
  assert_eq yes "$([ -f "$T/datar/masuk--gagal.png" ] && echo yes || echo no)" "--datar: screenshot langsung di folder tujuan"
  # state di tiket.json yang tidak dikenal layar harus gagal
  python3 - <<'P'
import json
p="prototypes/CONTOH-1/tiket.json"; t=json.load(open(p)); t["layar"][0]["state"].append("hantu"); json.dump(t,open(p,"w"))
P
  assert_exit 1 "test-states: state yang tidak dikenal layar → gagal" -- node tools/test-states.cjs CONTOH-1 --out "$T/shots2"
  git -C "$D" checkout -q -- . 2>/dev/null; cp "$TPL/prototypes/CONTOH-1/tiket.json" prototypes/CONTOH-1/tiket.json
  # error skrip harus tertangkap
  echo 'tidakAda();' >> prototypes/CONTOH-1/masuk.js
  assert_exit 1 "test-states: error skrip → gagal" -- node tools/test-states.cjs CONTOH-1 --out "$T/shots3"
  cp "$TPL/prototypes/CONTOH-1/masuk.js" prototypes/CONTOH-1/masuk.js
  # kontras rendah dan tombol tanpa nama harus tertangkap
  cat >> prototypes/CONTOH-1/masuk.css <<'C'
.teks-redup { color: var(--color-border-default); }
C
  sed -i.bak 's#<button class="tombol tombol--penuh" type="submit" data-bagian="kirim">Masuk</button>#<button class="tombol tombol--penuh" type="submit" data-bagian="kirim">Masuk</button><button type="button" class="tombol"></button>#' prototypes/CONTOH-1/masuk.html
  node tools/a11y-check.cjs CONTOH-1 --out "$T/a11y2" > "$T/a11y.out" 2>&1; rc=$?
  assert_eq 1 "$rc" "a11y-check: ada temuan → exit 1"
  assert_eq yes "$(grep -q '\[1.4.3\] kontras' "$T/a11y.out" && echo yes || echo no)" "a11y-check: kontras rendah tertangkap"
  assert_eq yes "$(grep -q '\[4.1.2\] nama' "$T/a11y.out" && echo yes || echo no)" "a11y-check: tombol tanpa nama tertangkap"
  # pembanding screenshot
  assert_exit 0 "compare-shots: gambar sama" -- node tools/compare-shots.cjs "$T/shots/CONTOH-1/masuk--kosong.png" "$T/shots/CONTOH-1/masuk--kosong.png"
  node tools/compare-shots.cjs "$T/shots/CONTOH-1/masuk--kosong.png" "$T/shots/CONTOH-1/masuk--gagal.png" --out "$T/selisih.png" >/dev/null 2>&1
  assert_eq 1 $? "compare-shots: gambar beda → exit 1"
  assert_eq yes "$([ -s "$T/selisih.png" ] && echo yes || echo no)" "compare-shots: gambar selisih ditulis"
  mkdir -p "$T/m" "$T/p"; cp "$T/shots/CONTOH-1/masuk--kosong.png" "$T/m/"; cp "$T/shots/CONTOH-1/masuk--kosong.png" "$T/shots/CONTOH-1/masuk--gagal.png" "$T/p/"
  node tools/compare-shots.cjs --mockup "$T/m" --prototipe "$T/p" --out "$T/s" > "$T/cmp.out" 2>&1
  assert_eq 1 $? "compare-shots: state tanpa mockup → exit 1"
  assert_eq yes "$(grep -q '^tanpa-mockup *masuk--gagal.png' "$T/cmp.out" && echo yes || echo no)" "compare-shots: melaporkan yang tidak berpasangan"
else
  echo "  lewati: Playwright/Chromium tidak tersedia"
fi
echo "tools_test FAILS=$FAILS"; exit $FAILS
