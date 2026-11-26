#!/usr/bin/env bash
# install.sh: tiap coding agent dapat skill, hook guard, dan instruksi; idempotent; project scope tidak ter-commit;
# tidak menimpa skill/agen/hook milik workflow lain.
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
is_link() { [ -L "$1" ] && echo yes || echo no; }
guard_n() { jq --arg ev "$2" --arg c "\"$REPO/hooks/guard.sh\"" '[.hooks[$ev][]? | select(any(.hooks[]?; .command == $c))] | length' "$1"; }
I=(bash "$REPO/install.sh" --no-launchd)

# ---- global, claude: hook lain (termasuk guard workflow lain) tetap ----
H="$T/home"; mkdir -p "$H/.claude"
echo '{"hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"\"/lain/mobile/hooks/guard.sh\""}]}]}}' > "$H/.claude/settings.json"
assert_exit 0 "install run 1" -- "${I[@]}" --home "$H"
assert_exit 0 "install run 2 (idempotent)" -- "${I[@]}" --home "$H"
S="$H/.claude/settings.json"
assert_eq "$REPO" "$(cd "$H/.agent-workflow/uiux" && pwd -P)" "jangkar ~/.agent-workflow/uiux"
assert_eq yes "$(is_link "$H/.claude/skills/validate-tiket")" "skill flow ter-link"
assert_eq yes "$(is_link "$H/.claude/skills/wire-states")" "skill khas ter-link"
assert_eq no "$([ -e "$H/.claude/skills/_shared" ] && echo yes || echo no)" "_shared bukan skill"
assert_eq 43 "$(find "$H/.claude/skills" -maxdepth 1 -type l | wc -l | tr -d ' ')" "43 skill (5 flow + 38 khas)"
assert_eq yes "$(is_link "$H/.claude/agents/prototyper.md")" "agen ter-link"
assert_eq 1 "$(guard_n "$S" PreToolUse)" "guard hook sekali"
assert_eq 1 "$(jq '[.hooks.PreToolUse[]|select(.hooks[0].command=="\"/lain/mobile/hooks/guard.sh\"")]|length' "$S")" "guard workflow lain tidak tertimpa"
assert_eq 'Bash|Edit|Write|MultiEdit|NotebookEdit|mcp__.*Atlassian.*' "$(jq -r --arg c "\"$REPO/hooks/guard.sh\"" '.hooks.PreToolUse[]|select(.hooks[0].command==$c)|.matcher' "$S")" "matcher guard"
assert_eq yes "$([ -f "$S.bak-uiux-workflow" ] && echo yes || echo no)" "backup dibuat"
assert_eq 0 "$(guard_n "$S.bak-uiux-workflow" PreToolUse)" "backup = isi asli"
assert_eq 1 "$(grep -c '^# Agent workflow UI/UX' "$H/.claude/CLAUDE.md")" "instruksi global sekali"
c=$(jq -r --arg c "\"$REPO/hooks/guard.sh\"" '.hooks.PreToolUse[]|select(.hooks[0].command==$c)|.hooks[0].command' "$S")
assert_eq 0 "$(echo '{"tool_name":"Read"}' | sh -c "$c" >/dev/null 2>&1; echo $?)" "perintah hook jalan lewat shell"

# ---- bentrokan nama dengan workflow lain: berhenti tanpa mengubah apa pun ----
H2="$T/home2"; mkdir -p "$H2/.claude/skills" "$H2/.claude/agents" "$T/mobile/skills/validate-tiket"
ln -s "$T/mobile/skills/validate-tiket" "$H2/.claude/skills/validate-tiket"
echo x > "$H2/.claude/agents/spv.md"
"${I[@]}" --home "$H2" >"$T/out" 2>"$T/err"; rc=$?
assert_eq 3 "$rc" "bentrokan → exit 3"
assert_eq yes "$(grep -q 'validate-tiket' "$T/err" && grep -q 'spv.md' "$T/err" && echo yes || echo no)" "pesan menyebut skill dan agen yang bentrok"
assert_eq "$T/mobile/skills/validate-tiket" "$(readlink "$H2/.claude/skills/validate-tiket")" "skill pihak lain utuh"
assert_eq no "$([ -e "$H2/.claude/skills/develop-tiket" ] && echo yes || echo no)" "tidak ada skill terpasang sebagian"
assert_eq no "$([ -e "$H2/.claude/settings.json" ] && echo yes || echo no)" "settings tidak disentuh"
assert_eq no "$([ -e "$H2/.agent-workflow/uiux" ] && echo yes || echo no)" "jangkar tidak dibuat"
assert_exit 0 "--force menimpa" -- "${I[@]}" --home "$H2" --force
assert_eq "$REPO/skills/validate-tiket" "$(readlink "$H2/.claude/skills/validate-tiket")" "--force: skill menunjuk repo ini"
assert_eq yes "$(is_link "$H2/.claude/agents/spv.md")" "--force: agen jadi symlink"

# ---- global, semua agen ----
H3="$T/home3"; mkdir -p "$H3/.gemini"
echo '{"theme":"x","hooks":{"BeforeTool":[{"matcher":"x","hooks":[{"type":"command","command":"other"}]}]}}' > "$H3/.gemini/settings.json"
assert_exit 0 "global all run 1" -- "${I[@]}" --home "$H3" --agent all --scope global
assert_exit 0 "global all run 2" -- "${I[@]}" --home "$H3" --agent all --scope global
assert_eq yes "$(is_link "$H3/.agents/skills/develop-tiket")" "codex skill di ~/.agents/skills"
assert_eq yes "$(is_link "$H3/.gemini/skills/rilis-tiket")" "gemini skill"
assert_eq yes "$(is_link "$H3/.cursor/skills/audit-issue")" "cursor skill"
assert_eq yes "$(is_link "$H3/.config/opencode/skills/branch-manager")" "opencode skill"
assert_eq 1 "$(guard_n "$H3/.codex/hooks.json" PreToolUse)" "codex hook sekali"
assert_eq 1 "$(guard_n "$H3/.gemini/settings.json" BeforeTool)" "gemini hook sekali"
assert_eq x "$(jq -r .theme "$H3/.gemini/settings.json")" "gemini setting lain tetap"
assert_eq other "$(jq -r '.hooks.BeforeTool[0].hooks[0].command' "$H3/.gemini/settings.json")" "gemini hook lain tetap"
assert_eq 1 "$(jq --arg c "\"$REPO/hooks/guard.sh\"" '[.hooks.preToolUse[]|select(.command==$c)]|length' "$H3/.cursor/hooks.json")" "cursor hook sekali"
assert_eq yes "$(grep -q "\"$REPO/hooks/guard.sh\"" "$H3/.config/opencode/plugins/uiux-workflow-guard.js" && echo yes || echo no)" "opencode plugin menunjuk guard"
for f in .claude/CLAUDE.md .codex/AGENTS.md .gemini/GEMINI.md .config/opencode/AGENTS.md; do
  assert_eq 1 "$(grep -c '^# Agent workflow UI/UX' "$H3/$f")" "instruksi sekali: $f"
done

# ---- project scope ----
P="$T/proj"; git init -q "$P"; echo "# Tim" > "$P/AGENTS.md"; git -C "$P" add AGENTS.md
H4="$T/home4"; mkdir -p "$H4"
assert_exit 0 "project run 1" -- "${I[@]}" --home "$H4" --agent all --scope project --project "$P"
assert_exit 0 "project run 2" -- "${I[@]}" --home "$H4" --agent all --scope project --project "$P"
assert_eq yes "$(is_link "$P/.claude/skills/develop-tiket")" "project claude skill"
assert_eq 1 "$(guard_n "$P/.claude/settings.local.json" PreToolUse)" "project claude hook di settings.local.json"
assert_eq no "$([ -e "$P/.claude/settings.json" ] && echo yes || echo no)" "project: settings.json tim tidak disentuh"
assert_eq 1 "$(grep -c '^# Agent workflow UI/UX' "$P/AGENTS.md")" "AGENTS.md: blok sekali walau codex+opencode"
assert_eq 1 "$(grep -c '^alwaysApply: true' "$P/.cursor/rules/uiux-workflow.mdc")" "cursor rule alwaysApply"
assert_eq yes "$(is_link "$H4/.agent-workflow/uiux")" "project scope tetap membuat jangkar"
assert_eq no "$([ -e "$H4/.claude" ] && echo yes || echo no)" "project scope tidak menyentuh ~/.claude"
untracked=$(git -C "$P" status --porcelain --untracked-files=all | grep -v ' AGENTS.md$\| GEMINI.md$' || true)
assert_eq "" "$untracked" "project: file buatan installer di-exclude (kecuali AGENTS.md/GEMINI.md)"

# ---- path repo berspasi ----
R="$T/my repo"; mkdir -p "$R"; cp -R "$REPO/install.sh" "$REPO/hooks" "$REPO/skills" "$REPO/agents" "$REPO/templates" "$REPO/launchd" "$R/" 2>/dev/null
rm -rf "$R/templates/design-repo/node_modules"
H5="$T/home5"; mkdir -p "$H5"
assert_exit 0 "install dari path berspasi" -- bash "$R/install.sh" --home "$H5" --no-launchd
c=$(jq -r '.hooks.PreToolUse[0].hooks[0].command' "$H5/.claude/settings.json")
assert_eq 0 "$(echo '{"tool_name":"Read"}' | sh -c "$c" >/dev/null 2>&1; echo $?)" "path berspasi: hook jalan lewat shell"

# ---- argumen salah ----
assert_exit 2 "agen tidak dikenal" -- "${I[@]}" --home "$T/h6" --agent vim
assert_exit 2 "scope salah" -- "${I[@]}" --home "$T/h6" --scope semua
assert_exit 2 "project = repo workflow" -- "${I[@]}" --home "$T/h6" --scope project --project "$REPO"

# ---- opencode plugin memanggil guard (butuh node) ----
if command -v node >/dev/null; then
  M="$T/main"; L="$T/linked"
  git init -q "$M"; git -C "$M" -c user.name=t -c user.email=t@t commit -q --allow-empty -m i; git -C "$M" worktree add -q -b x "$L"
  cp "$H3/.config/opencode/plugins/uiux-workflow-guard.js" "$T/p.mjs"
  r=$(cd "$T" && node --input-type=module -e "
    const { UiuxWorkflowGuard } = await import('./p.mjs');
    const h = (await UiuxWorkflowGuard({ directory: '$M' }))['tool.execute.before'];
    const out = [];
    for (const [tool, args] of [['bash',{command:'git push upstream x'}],['edit',{filePath:'$M/a.txt'}],['edit',{filePath:'$L/a.txt'}],['read',{filePath:'$M/a.txt'}]]) {
      try { await h({ tool }, { args }); out.push('allow'); } catch { out.push('block'); }
    }
    console.log(out.join(','));" 2>/dev/null)
  assert_eq "block,block,allow,allow" "$r" "opencode plugin: push upstream & edit worktree utama diblokir"
fi
exit $FAILS
