#!/usr/bin/env bash
# bin/: kunci, port pratinjau, mode audit, kerangka repo, pembersihan.
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
B="$REPO/bin"
T=$(mktemp -d); T=$(cd "$T" && pwd -P); trap 'rm -rf "$T"; [ -n "${SP:-}" ] && kill "$SP" 2>/dev/null' EXIT
export AGENT_LOCK_DIR="$T/locks" AGENT_WORKFLOW_STATE="$T/st" AGENT_LOCK_PID=$$

echo "-- design-lock.sh"
L="$B/design-lock.sh"
assert_exit 0 "acquire sesi desain" -- "$L" acquire "design:Aplikasi/Berkas A" UX-1-desainer1
assert_eq UX-1-desainer1 "$("$L" who "design:Aplikasi/Berkas A")" "who"
assert_exit 0 "acquire ulang oleh pemilik yang sama" -- "$L" acquire "design:Aplikasi/Berkas A" UX-1-desainer1
assert_exit 1 "pihak lain ditolak selama pemilik hidup" -- "$L" acquire "design:Aplikasi/Berkas A" UX-2-desainer1
assert_exit 0 "berkas lain bebas" -- "$L" acquire "design:Aplikasi/Berkas B" UX-2-desainer1
"$L" release "design:Aplikasi/Berkas A" UX-2-desainer1
assert_eq UX-1-desainer1 "$("$L" who "design:Aplikasi/Berkas A")" "release oleh bukan pemilik diabaikan"
assert_exit 0 "move ke pemilik baru" -- "$L" move "design:Aplikasi/Berkas A" UX-1-desainer1 UX-1-qa1
assert_eq UX-1-qa1 "$("$L" who "design:Aplikasi/Berkas A")" "pemilik setelah move"
"$L" release "design:Aplikasi/Berkas A" UX-1-qa1
assert_eq "" "$("$L" who "design:Aplikasi/Berkas A")" "bebas setelah release"
sleep 30 & DP=$!; AGENT_LOCK_PID=$DP "$L" acquire checkout:/x UX-9; kill $DP; wait $DP 2>/dev/null
assert_exit 0 "kunci milik proses mati diambil alih" -- "$L" acquire checkout:/x UX-10
assert_exit 2 "perintah salah" -- "$L" apa

echo "-- preview-port.sh"
P="$B/preview-port.sh"
export PREVIEW_PORT_MIN=47310 PREVIEW_PORT_MAX=47312
p1=$("$P" acquire UX-1-prototyper1); p2=$("$P" acquire UX-2-prototyper1)
assert_eq 47310 "$p1" "port pertama"
assert_eq 47311 "$p2" "port kedua untuk pemilik lain"
assert_eq UX-1-prototyper1 "$("$P" who 47310)" "pemilik port"
if command -v python3 >/dev/null; then
  python3 -m http.server 47312 --bind 127.0.0.1 >/dev/null 2>&1 & SP=$!
  for _ in 1 2 3 4 5 6 7 8 9 10; do (exec 3<>/dev/tcp/127.0.0.1/47312) 2>/dev/null && break; sleep 0.3; done
  assert_exit 1 "port yang sedang dipakai dilewati; rentang habis" -- "$P" acquire UX-3-prototyper1
  kill $SP 2>/dev/null; SP=''
fi
"$P" release 47310 UX-1-prototyper1
assert_eq 47310 "$("$P" acquire UX-4-prototyper1)" "port bebas dipakai lagi"

echo "-- audit-mode.sh"
M="$B/audit-mode.sh"
assert_exit 1 "status awal off" -- "$M" status
"$M" on; assert_exit 0 "status on" -- "$M" status
"$M" off; assert_exit 1 "status off lagi" -- "$M" status

echo "-- init-design-repo.sh"
I="$B/init-design-repo.sh"; D="$T/desain"
mkdir -p "$D"; echo "README milik user" > "$D/README.md"
assert_exit 0 "init" -- "$I" "$D"
assert_eq "README milik user" "$(cat "$D/README.md")" "berkas yang sudah ada tidak ditimpa"
for f in tokens/color.json prototypes/shared/state.js tools/scaffold.py .github/workflows/terbit.yml .nojekyll docs/design/kaidah/heuristik.md package.json build/css/tokens.css; do
  assert_eq yes "$([ -f "$D/$f" ] && echo yes || echo no)" "kerangka: $f"
done
assert_eq no "$([ -e "$D/node_modules" ] && echo yes || echo no)" "node_modules tidak ikut disalin"
assert_eq 8 "$(ls "$D"/docs/design/kaidah/*.md | wc -l | tr -d ' ')" "delapan berkas kaidah"
out=$("$I" "$D" | head -1); assert_eq yes "$(echo "$out" | grep -q '^init-design-repo: 0 berkas dibuat' && echo yes || echo no)" "idempotent"
echo "// lama" > "$D/tools/scaffold.py"; echo "/* user */" > "$D/prototypes/shared/components.css"
"$I" "$D" --update-tools >/dev/null
assert_eq yes "$(cmp -s "$D/tools/scaffold.py" "$REPO/templates/design-repo/tools/scaffold.py" && echo yes || echo no)" "--update-tools memperbarui alat"
assert_eq "/* user */" "$(cat "$D/prototypes/shared/components.css")" "--update-tools tidak menyentuh komponen"
assert_exit 2 "tujuan di dalam repo workflow ditolak" -- "$I" "$REPO/tmp-x"
assert_eq no "$([ -e "$REPO/tmp-x" ] && echo yes || echo no)" "penolakan tidak meninggalkan folder"
assert_exit 2 "tanpa argumen" -- "$I"

echo "-- housekeeping.sh"
H="$B/housekeeping.sh"; export HOME="$T/home"; mkdir -p "$HOME" "$T/st" "$T/tmp/uiux/UX-1"; export TMPDIR="$T/tmp"
rm -rf "$T/locks"
old() { touch -t 202001010000 "$@"; }
mkdir -p "$D/node_modules/a" "$D/laporan-uji/lama" "$D/laporan-uji/baru"; old "$D/node_modules/a" "$D/node_modules" "$D/laporan-uji/lama" "$T/tmp/uiux/UX-1"
echo "$D" > "$T/st/design-roots.txt"; echo "$T/bukan-repo" >> "$T/st/design-roots.txt"; mkdir -p "$T/bukan-repo/node_modules"; old "$T/bukan-repo/node_modules"
"$H" --dry-run >/dev/null
assert_eq yes "$([ -d "$D/node_modules" ] && echo yes || echo no)" "--dry-run tidak menghapus"
"$L" acquire design:x UX-1 >/dev/null; "$H" >/dev/null
assert_eq yes "$([ -d "$D/node_modules" ] && echo yes || echo no)" "dilewati selama ada kunci hidup"
"$L" release design:x UX-1; "$H" >/dev/null
assert_eq no "$([ -d "$D/node_modules" ] && echo yes || echo no)" "node_modules lama dihapus"
assert_eq no "$([ -e "$D/laporan-uji/lama" ] && echo yes || echo no)" "laporan uji lama dihapus"
assert_eq yes "$([ -d "$D/laporan-uji/baru" ] && echo yes || echo no)" "laporan uji baru tetap"
assert_eq no "$([ -e "$T/tmp/uiux/UX-1" ] && echo yes || echo no)" "berkas kerja sementara lama dihapus"
assert_eq yes "$([ -d "$T/bukan-repo/node_modules" ] && echo yes || echo no)" "folder yang bukan repo prototipe tidak disentuh"
for f in tokens build prototypes docs; do assert_eq yes "$([ -d "$D/$f" ] && echo yes || echo no)" "$f tidak pernah disentuh"; done
echo "bin_test FAILS=$FAILS"; exit $FAILS
