#!/usr/bin/env bash
# Adapter opsional: pasang workflow UI/UX ke coding agent (Claude Code, Codex, Gemini CLI, Cursor, OpenCode).
# Runtime agentic (src/agent, perintah `agent`) TIDAK membutuhkan ini. Idempotent.
#
# Usage: install.sh [--agent LIST] [--scope global|project] [--project DIR] [--home DIR] [--force] [--no-launchd]
#   --agent    claude,codex,gemini,cursor,opencode (pisah koma) atau all. Default: claude.
#   --scope    global  = untuk semua project di komputer ini (default)
#              project = hanya untuk satu project, biasanya repo prototipe (--project DIR, default folder saat ini)
#   --force    timpa skill/agen bernama sama milik workflow lain (mis. workflow Mobile). Tanpa ini installer berhenti.
#   --home     pasang ke HOME lain (tes); launchd tidak di-load.
#   --no-launchd  lewati job housekeeping macOS.
# Tanpa --agent/--scope dan dijalankan di terminal → menu interaktif.
set -euo pipefail
ADAPTER="$(cd "$(dirname "$0")" && pwd -P)"   # adapters/claude-code
REPO="$(cd "$ADAPTER/../.." && pwd -P)"       # akar repo: skills/, agents/, bin/
ALL_AGENTS="claude codex gemini cursor opencode"
DEST="$HOME"; CUSTOM=0; AGENTS=''; SCOPE=''; PROJ=''; LAUNCHD=1; FORCE=0

die() { echo "install.sh: $*" >&2; exit 2; }
while [ $# -gt 0 ]; do
  case $1 in
    --home) DEST="${2:?--home butuh folder}"; CUSTOM=1; shift 2;;
    --agent|--agents) AGENTS="${2:?--agent butuh nilai}"; shift 2;;
    --scope) SCOPE="${2:?--scope butuh nilai}"; shift 2;;
    --project) PROJ="${2:?--project butuh folder}"; shift 2;;
    --force) FORCE=1; shift;;
    --no-launchd) LAUNCHD=0; shift;;
    -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
    *) die "argumen tidak dikenal: $1 (lihat --help)";;
  esac
done

# ---------- pilihan interaktif ----------
if [ -z "$AGENTS$SCOPE" ] && [ -t 0 ] && [ -t 1 ]; then
  echo "Coding agent yang dipasangi workflow (pisah spasi/koma, Enter = claude):"
  echo "  1) claude    Claude Code"
  echo "  2) codex     OpenAI Codex CLI"
  echo "  3) gemini    Gemini CLI"
  echo "  4) cursor    Cursor"
  echo "  5) opencode  OpenCode"
  echo "  6) all       semua di atas"
  printf '> '; read -r ans || ans=''
  AGENTS=''
  for a in $(echo "${ans:-1}" | tr ',' ' '); do
    case $a in 1) a=claude;; 2) a=codex;; 3) a=gemini;; 4) a=cursor;; 5) a=opencode;; 6) a=all;; esac
    AGENTS="$AGENTS,$a"
  done
  echo "Scope:"
  echo "  1) global   semua project di komputer ini"
  echo "  2) project  hanya satu project (disarankan: repo prototipe, terutama bila workflow Mobile terpasang global)"
  printf '> '; read -r ans || ans=''
  case ${ans:-1} in 2|project) SCOPE=project;; *) SCOPE=global;; esac
  if [ "$SCOPE" = project ] && [ -z "$PROJ" ]; then
    printf 'Folder project [%s]: ' "$PWD"; read -r ans || ans=''
    PROJ="${ans:-$PWD}"
  fi
fi
[ -n "$AGENTS" ] || AGENTS=claude
[ -n "$SCOPE" ] || SCOPE=global
case $SCOPE in global|project) ;; *) die "--scope harus global atau project";; esac
AGENTS=$(echo "$AGENTS" | tr ',' ' ' | tr 'A-Z' 'a-z')
case " $AGENTS " in *' all '*) AGENTS=$ALL_AGENTS;; esac
for a in $AGENTS; do case " $ALL_AGENTS " in *" $a "*) ;; *) die "agen tidak dikenal: $a (pilihan: $ALL_AGENTS, all)";; esac; done
if [ "$SCOPE" = project ]; then
  PROJ="$(cd "${PROJ:-$PWD}" 2>/dev/null && pwd -P)" || die "folder project tidak ada"
  [ "$PROJ" != "$REPO" ] || die "--project tidak boleh repo workflow ini sendiri"
fi
command -v jq >/dev/null || die "jq tidak ditemukan (brew install jq)"

GUARD="$ADAPTER/hooks/guard.sh"
GUARD_CMD="\"$GUARD\""
BAK=bak-uiux-workflow
NOTES=''
note() { NOTES="$NOTES
- $*"; }

# ---------- helper ----------
# project scope: file buatan installer (symlink/path lokal) jangan sampai ter-commit
exclude() { # relpath
  [ "$SCOPE" = project ] || return 0
  local ex
  ex=$(git -C "$PROJ" rev-parse --git-path info/exclude 2>/dev/null) || return 0
  case $ex in /*) ;; *) ex="$PROJ/$ex";; esac
  mkdir -p "$(dirname "$ex")"
  grep -qxF "/$1" "$ex" 2>/dev/null || echo "/$1" >> "$ex"
}

# Bentrokan nama sudah diperiksa sebelum titik ini; yang sampai ke sini milik kita atau diizinkan --force.
link() { # target linkpath
  if [ -e "$2" ] && [ ! -L "$2" ]; then rm -rf "$2"; fi
  ln -sfn "$1" "$2"
}

link_skills() { # dir relpath-for-exclude
  local dir=$1 rel=$2 d n
  mkdir -p "$dir"
  for d in "$REPO"/skills/*/; do
    n=$(basename "$d")
    [ "$n" = _shared ] && continue
    link "${d%/}" "$dir/$n"
    exclude "$rel/$n"
  done
}

json_init() { # file → ada + backup isi asli pertama (project: file baru & backup di-exclude dari git)
  mkdir -p "$(dirname "$1")"
  [ -f "$1" ] || { echo '{}' > "$1"; exclude "${1#"$PROJ"/}"; }
  [ -e "$1.$BAK" ] || cp "$1" "$1.$BAK"
  exclude "${1#"$PROJ"/}.$BAK"
  if [ "$SCOPE" = project ] && git -C "$PROJ" ls-files --error-unmatch "$1" >/dev/null 2>&1; then
    note "$1 ter-commit di repo project: hook guard ditambahkan, periksa sebelum commit."
  fi
}

json_apply() { # file jq-filter [jq args...]
  local f=$1 flt=$2 tmp; shift 2
  tmp=$(mktemp)
  jq "$@" "$flt" "$f" > "$tmp" || { rm -f "$tmp"; die "gagal memperbarui $f (JSON rusak?)"; }
  mv "$tmp" "$f"
}

# hook gaya Claude (Claude Code, Codex, Gemini CLI): .hooks[EVENT] = [{matcher, hooks:[{type,command}]}]
# Entri dikenali dari perintah yang persis sama, supaya guard workflow lain (mis. Mobile) tidak tertimpa.
merge_hook() { # file event matcher
  json_init "$1"
  json_apply "$1" '
    def isg: (.command | tostring) == $cmd;
    def isguard: any((.hooks // [])[]?; isg);
    .hooks[$ev] = ((.hooks[$ev] // [])
      | if any(.[]; isguard) then map(if isguard then .matcher = $m else . end)
        else . + [{matcher:$m, hooks:[{type:"command",command:$cmd}]}] end)' \
    --arg ev "$2" --arg m "$3" --arg cmd "$GUARD_CMD"
}

append_instructions() { # file [frontmatter untuk file baru]
  local f=$1 T="$ADAPTER/templates/agent-instructions.md"
  [ -f "$T" ] || return 0
  mkdir -p "$(dirname "$f")"
  grep -qsE '^# Agent workflow UI/UX' "$f" && return 0
  if [ -n "${2:-}" ] && [ ! -s "$f" ]; then printf '%s\n' "$2" > "$f"; fi
  { [ -s "$f" ] && echo; cat "$T"; } >> "$f"
  if [ "$SCOPE" = project ] && git -C "$PROJ" ls-files --error-unmatch "$f" >/dev/null 2>&1; then
    note "$f ter-commit di repo project: blok workflow ditambahkan di bawahnya, periksa sebelum commit."
  fi
}

# ---------- tempat skill tiap agen ----------
skills_dir() { # agen -> SKILLS (abs) + SKILLS_REL
  case $1 in
    claude) if [ "$SCOPE" = global ]; then SKILLS="$DEST/.claude/skills"; else SKILLS="$PROJ/.claude/skills"; fi; SKILLS_REL=.claude/skills;;
    codex) if [ "$SCOPE" = global ]; then SKILLS="$DEST/.agents/skills"; else SKILLS="$PROJ/.agents/skills"; fi; SKILLS_REL=.agents/skills;;
    gemini) if [ "$SCOPE" = global ]; then SKILLS="$DEST/.gemini/skills"; else SKILLS="$PROJ/.gemini/skills"; fi; SKILLS_REL=.gemini/skills;;
    cursor) if [ "$SCOPE" = global ]; then SKILLS="$DEST/.cursor/skills"; else SKILLS="$PROJ/.cursor/skills"; fi; SKILLS_REL=.cursor/skills;;
    opencode)
      if [ "$SCOPE" = global ]; then
        if [ "$CUSTOM" = 1 ]; then OC="$DEST/.config/opencode"; else OC="${XDG_CONFIG_HOME:-$DEST/.config}/opencode"; fi
      else OC="$PROJ/.opencode"; fi
      SKILLS="$OC/skills"; SKILLS_REL=.opencode/skills;;
  esac
}

# ---------- periksa bentrokan dulu, sebelum mengubah apa pun ----------
if [ "$FORCE" != 1 ]; then
  CLASH=''
  check_clash() { # dir names...
    local dir=$1 n cur; shift
    for n; do
      if [ -L "$dir/$n" ]; then
        cur=$(readlink "$dir/$n"); case $cur in "$REPO"/*) ;; *) CLASH="$CLASH
  $dir/$n -> $cur";; esac
      elif [ -e "$dir/$n" ]; then CLASH="$CLASH
  $dir/$n (bukan symlink)"; fi
    done
  }
  names=$(for d in "$REPO"/skills/*/; do n=$(basename "$d"); [ "$n" = _shared ] || echo "$n"; done)
  for a in $AGENTS; do
    skills_dir "$a"
    # shellcheck disable=SC2086
    check_clash "$SKILLS" $names
    if [ "$a" = claude ]; then
      # shellcheck disable=SC2046
      check_clash "$(dirname "$SKILLS")/agents" $(for f in "$REPO"/agents/*.md; do basename "$f"; done)
    fi
  done
  if [ -n "$CLASH" ]; then
    echo "install.sh: nama skill/agen berikut sudah dipakai pihak lain; tidak ada yang diubah:$CLASH" >&2
    echo "Workflow UI/UX memakai nama perintah yang sama dengan workflow Mobile (validate-tiket, develop-tiket, ...)." >&2
    echo "Pilihan: pasang per project di repo prototipe (--scope project --project <repo prototipe>), atau --force untuk menimpa." >&2
    exit 3
  fi
fi
# jangkar netral: semua skill/agen merujuk ~/.agent-workflow/uiux (lihat rules.md → Lokasi)
mkdir -p "$DEST/.agent-workflow"
ln -sfn "$REPO" "$DEST/.agent-workflow/uiux"

# ---------- per agen ----------
install_claude() {
  local C S f
  if [ "$SCOPE" = global ]; then C="$DEST/.claude"; S="$C/settings.json"; else C="$PROJ/.claude"; S="$C/settings.local.json"; fi
  skills_dir claude; link_skills "$SKILLS" "$SKILLS_REL"
  mkdir -p "$C/agents"
  for f in "$REPO"/agents/*.md; do
    [ -e "$f" ] || continue
    link "$f" "$C/agents/$(basename "$f")"; exclude ".claude/agents/$(basename "$f")"
  done
  merge_hook "$S" PreToolUse 'Bash|Edit|Write|MultiEdit|NotebookEdit|mcp__.*Atlassian.*'
  if [ "$SCOPE" = global ]; then append_instructions "$C/CLAUDE.md"
  else append_instructions "$PROJ/CLAUDE.local.md"; exclude CLAUDE.local.md; exclude .claude/settings.local.json; fi
}

install_codex() {
  local C
  if [ "$SCOPE" = global ]; then
    if [ "$CUSTOM" = 1 ]; then C="$DEST/.codex"; else C="${CODEX_HOME:-$DEST/.codex}"; fi
  else C="$PROJ/.codex"; fi
  skills_dir codex; link_skills "$SKILLS" "$SKILLS_REL"
  merge_hook "$C/hooks.json" PreToolUse 'Bash|apply_patch'
  exclude .codex/hooks.json
  if [ "$SCOPE" = global ]; then append_instructions "$C/AGENTS.md"; else append_instructions "$PROJ/AGENTS.md"; fi
  note "Codex: buka Codex lalu jalankan /hooks untuk me-review dan trust hook guard (hook baru dilewati sampai di-trust)."
}

install_gemini() {
  local G
  if [ "$SCOPE" = global ]; then G="$DEST/.gemini"; else G="$PROJ/.gemini"; fi
  skills_dir gemini; link_skills "$SKILLS" "$SKILLS_REL"
  merge_hook "$G/settings.json" BeforeTool 'run_shell_command|write_file|replace'
  if [ "$SCOPE" = global ]; then append_instructions "$G/GEMINI.md"; else append_instructions "$PROJ/GEMINI.md"; fi
}

install_cursor() {
  local U H
  if [ "$SCOPE" = global ]; then U="$DEST/.cursor"; else U="$PROJ/.cursor"; fi
  skills_dir cursor; link_skills "$SKILLS" "$SKILLS_REL"
  H="$U/hooks.json"
  json_init "$H"
  json_apply "$H" '
    def isguard: (.command | tostring) == $cmd;
    .version = (.version // 1)
    | .hooks.preToolUse = ((.hooks.preToolUse // [])
      | if any(.[]; isguard) then map(if isguard then .matcher = $m else . end)
        else . + [{command:$cmd, matcher:$m}] end)' \
    --arg m 'Shell|Write|Delete' --arg cmd "$GUARD_CMD"
  if [ "$SCOPE" = global ]; then
    note "Cursor: aturan global bukan file. Tempel isi adapters/claude-code/templates/agent-instructions.md ke Cursor Settings → Rules → User Rules."
  else
    append_instructions "$PROJ/.cursor/rules/uiux-workflow.mdc" $'---\ndescription: Agent workflow UI/UX (UIUX-Agent-Workflow)\nalwaysApply: true\n---'
    exclude .cursor/rules/uiux-workflow.mdc; exclude .cursor/hooks.json
  fi
}

install_opencode() {
  local g
  skills_dir opencode; link_skills "$SKILLS" "$SKILLS_REL"
  mkdir -p "$OC/plugins"
  g=$(jq -cn --arg g "$GUARD" '$g')
  GUARD_JSON="$g" python3 -c 'import os,sys; print(open(sys.argv[1]).read().replace("__GUARD__", os.environ["GUARD_JSON"]), end="")' \
    "$ADAPTER/templates/opencode-guard.js" > "$OC/plugins/uiux-workflow-guard.js"
  exclude .opencode/plugins/uiux-workflow-guard.js
  if [ "$SCOPE" = global ]; then append_instructions "$OC/AGENTS.md"; else append_instructions "$PROJ/AGENTS.md"; fi
}

for a in $AGENTS; do "install_$a"; echo "ok: $a ($SCOPE)"; done

# ---------- housekeeping (per mesin, tidak tergantung agen) ----------
P="$ADAPTER/launchd/com.uiuxworkflow.housekeeping.plist"
mkdir -p "$DEST/.agent-workflow/logs"
if [ "$LAUNCHD" = 1 ] && [ -f "$P" ] && [ "$(uname -s)" = Darwin ]; then
  out="$DEST/Library/LaunchAgents/$(basename "$P")"
  mkdir -p "$(dirname "$out")"
  sed -e "s|__UIUX_WORKFLOW_DIR__|$REPO|g" -e "s|__HOME__|$DEST|g" "$P" > "$out"
  if [ "$CUSTOM" = 0 ] && command -v launchctl >/dev/null; then
    launchctl bootout "gui/$(id -u)" "$out" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$out"
  fi
elif [ "$LAUNCHD" = 1 ] && [ "$(uname -s)" != Darwin ]; then
  note "Bukan macOS: job housekeeping tidak dipasang. Jadwalkan sendiri bila perlu (cron): bash $REPO/bin/housekeeping.sh"
fi

if [ "$SCOPE" = project ]; then echo "installed into $PROJ (project) + jangkar $DEST/.agent-workflow/uiux"
else echo "installed into $DEST"; fi
[ -z "$NOTES" ] || echo "Catatan:$NOTES"
