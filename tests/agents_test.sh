#!/usr/bin/env bash
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
# fm FILE KEY -> nilai KEY di blok frontmatter (kosong bila tidak ada)
fm() { awk -v k="$2" 'NR==1&&$0!="---"{exit} NR>1&&$0=="---"{exit} NR>1&&index($0,k": ")==1{print substr($0,length(k)+3)}' "$1"; }

n_agents=0
for pair in spv:opus validator:opus planner:claude-fable-5-2 ux-researcher:opus information-architect:sonnet desainer-visual:opus prototyper:sonnet penulis-ux:sonnet qa:sonnet reviewer:opus release:haiku auditor:opus pjm:sonnet; do
  n=${pair%%:*} m=${pair#*:} f="$REPO/agents/$n.md"; n_agents=$((n_agents+1))
  assert_eq yes "$([ -f "$f" ] && echo yes || echo no)" "agents/$n.md ada"
  [ -f "$f" ] || continue
  assert_eq "$n" "$(fm "$f" name)" "$n: name"
  assert_eq "$m" "$(fm "$f" model)" "$n: model"
  assert_eq yes "$([ -n "$(fm "$f" description)" ] && echo yes || echo no)" "$n: description"
  assert_eq yes "$(grep -q '^## Tidak boleh' "$f" && echo yes || echo no)" "$n: punya bagian Tidak boleh"
  assert_eq yes "$(grep -q 'skills/_shared/rules.md' "$f" && echo yes || echo no)" "$n: merujuk rules.md"
  tools=$(fm "$f" tools)
  case $n in
    prototyper|penulis-ux|qa)
      assert_eq yes "$([ -n "$tools" ] && echo yes || echo no)" "$n: tools eksplisit"
      assert_eq no "$(printf '%s' "$tools" | grep -q 'mcp__' && echo yes || echo no)" "$n: tanpa tool MCP (tidak menyentuh tiket/platform desain)" ;;
    *) assert_eq "" "$tools" "$n: mewarisi semua tool" ;;
  esac
done
assert_eq "$n_agents" "$(ls "$REPO"/agents/*.md | wc -l | tr -d ' ')" "tidak ada agen di luar daftar"

# tiap peran di tabel rules.md punya berkas, dan sebaliknya
names=$(sed -n '/^\*\*Nama agen\*\*/,/^## /p' "$REPO/skills/_shared/rules.md" | grep -oE '^\| [^|]+ \| `[a-z-]+` \|' | grep -oE '`[a-z-]+`' | tr -d '`')
assert_eq "$n_agents" "$(echo "$names" | wc -w | tr -d ' ')" "tabel Nama agen memuat semua peran"
for n in $names; do
  assert_eq yes "$([ -f "$REPO/agents/$n.md" ] && echo yes || echo no)" "subagent_type $n di rules.md punya berkas"
done

# tiap rujukan ke agen, dokumen bersama, skill, dan skrip harus ada di repo
files=$(ls "$REPO"/agents/*.md "$REPO"/skills/*/*.md "$REPO"/adapters/claude-code/templates/agent-instructions.md)
for r in $(cat $files | grep -oE 'agent-workflow/uiux/agents/[a-z-]+\.md' | sort -u); do
  assert_eq yes "$([ -f "$REPO/agents/${r##*/}" ] && echo yes || echo no)" "rujukan $r ada"
done
for r in $(cat $files | grep -oE 'agent-workflow/uiux/skills/_shared/[a-z-]+\.md' | sort -u); do
  assert_eq yes "$([ -f "$REPO/skills/_shared/${r##*/}" ] && echo yes || echo no)" "rujukan $r ada"
done
for r in $(cat $files | grep -oE 'UIUX_WORKFLOW_DIR/bin/[A-Za-z0-9_.-]+' | sort -u); do
  assert_eq yes "$([ -x "$REPO/bin/${r##*/}" ] && echo yes || echo no)" "skrip $r ada dan bisa dijalankan"
done
for r in $(cat $files | grep -oE 'tools/[a-z-]+\.(py|cjs)' | sort -u); do
  assert_eq yes "$([ -f "$REPO/templates/design-repo/$r" ] && echo yes || echo no)" "alat $r ada di kerangka repo prototipe"
done
for r in $(cat $files | grep -oE 'docs/design/kaidah/[a-z-]+\.md' | sort -u); do
  assert_eq yes "$([ -f "$REPO/templates/design-repo/$r" ] && echo yes || echo no)" "berkas kaidah $r ada"
done
# repo publik: tanpa path pengguna, tanpa sisa istilah workflow Mobile yang tidak berlaku di sini
assert_eq "" "$(grep -lE '/Users/|/home/[a-z]|@gmail' $files 2>/dev/null)" "tanpa path atau identitas pribadi"
assert_eq "" "$(grep -lE 'device-(lock|pick)\.sh|Maestro|Schemathesis|build:heavy|AGENT_WORKFLOW_DIR|agent-workflow/repo' $files 2>/dev/null)" "tanpa sisa istilah workflow Mobile"
if [ -f "$REPO/.private-denylist" ]; then
  assert_eq "" "$(git -C "$REPO" grep -lwFf <(grep -v '^[[:space:]]*$' "$REPO/.private-denylist") -- . ':!.private-denylist' 2>/dev/null)" "tanpa kata dari .private-denylist"
fi
echo "agents_test FAILS=$FAILS"; exit $FAILS
