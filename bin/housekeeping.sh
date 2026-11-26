#!/usr/bin/env bash
# Pembersihan berkala repo prototipe: node_modules, laporan uji lama, dan berkas kerja sementara.
# Usage: housekeeping.sh [--dry-run]
# Folder yang dibersihkan: tiap baris ${AGENT_WORKFLOW_STATE:-~/.agent-workflow}/design-roots.txt (diisi user;
# folder repo prototipe dan worktree-nya ikut lewat `git worktree list`).
#   node_modules/                              tidak disentuh > ${HK_NODE_DAYS:-14} hari -> dihapus (npm ci membuatnya lagi)
#   laporan-uji/, test-results/, playwright-report/   isi > ${HK_REPORT_DAYS:-7} hari -> dihapus
#   ${TMPDIR:-/tmp}/uiux/*                     > ${HK_REPORT_DAYS:-7} hari -> dihapus
# Tidak pernah disentuh: tokens/, build/ (hasil bangun token ikut di-commit), prototypes/, docs/, .git.
# Dilewati bila ada kunci hidup di ~/.agent-workflow/locks (agen sedang bekerja). Overrides (tes): HK_NOW AGENT_LOCK_DIR
set -u
[ -n "${HOME:-}" ] || { echo "housekeeping: HOME kosong" >&2; exit 1; }
AW="${AGENT_WORKFLOW_STATE:-$HOME/.agent-workflow}"; LOG="$AW/logs/uiux-housekeeping.log"
mkdir -p "$AW/logs"
DRY=0; [ "${1:-}" = --dry-run ] && DRY=1
NODE_DAYS=${HK_NODE_DAYS:-14}; REPORT_DAYS=${HK_REPORT_DAYS:-7}
log() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }

busy() {
  local d pid
  for d in "${AGENT_LOCK_DIR:-$AW/locks}"/*; do
    [ -d "$d" ] || continue
    pid=$(cat "$d/pid" 2>/dev/null)
    [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null && return 0
  done
  return 1
}
del() { # path
  case $1 in ''|/|"$HOME"|*..*) log "TOLAK $1"; return;; esac
  if [ "$DRY" = 1 ]; then log "akan hapus $1"; else rm -rf "$1" && log "hapus $1"; fi
}
old() { # path days -> 0 bila tidak ada berkas yang diubah dalam N hari terakhir
  [ -z "$(find "$1" -mindepth 1 -maxdepth 2 -mtime -"$2" -print -quit 2>/dev/null)" ]
}
clean_root() { # folder repo/worktree
  local r=$1 d f
  [ -d "$r/tokens" ] && [ -d "$r/prototypes" ] || { log "lewati (bukan repo prototipe): $r"; return; }
  [ -d "$r/node_modules" ] && old "$r/node_modules" "$NODE_DAYS" && del "$r/node_modules"
  for d in laporan-uji test-results playwright-report; do
    [ -d "$r/$d" ] || continue
    while IFS= read -r f; do del "$f"; done < <(find "$r/$d" -mindepth 1 -maxdepth 1 -mtime +"$REPORT_DAYS" 2>/dev/null)
  done
}

if busy; then log "lewati: ada agen yang memegang kunci"; exit 0; fi
list="$AW/design-roots.txt"
if [ -f "$list" ]; then
  while IFS= read -r r || [ -n "$r" ]; do
    r=${r%"${r##*[![:space:]]}"}
    case $r in ''|'#'*) continue;; esac
    case $r in '~/'*) r="$HOME/${r#\~/}";; esac
    [ -d "$r" ] || { log "lewati (tidak ada): $r"; continue; }
    wts=$(git -C "$r" worktree list --porcelain 2>/dev/null | sed -n 's/^worktree //p')
    [ -n "$wts" ] || wts=$r
    while IFS= read -r w; do [ -n "$w" ] && clean_root "$w"; done <<< "$wts"
  done < "$list"
else
  log "design-roots.txt belum ada: hanya membersihkan berkas sementara"
fi
T="${TMPDIR:-/tmp}/uiux"
if [ -d "$T" ]; then
  while IFS= read -r f; do del "$f"; done < <(find "$T" -mindepth 1 -maxdepth 2 -mtime +"$REPORT_DAYS" 2>/dev/null)
fi
log "selesai"
