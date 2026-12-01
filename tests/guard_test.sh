#!/usr/bin/env bash
# hooks/guard.sh: pagar khas UI/UX (kode aplikasi, repo prototipe, gh-pages, Pages, merge) + pagar turunan Mobile.
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
G="$REPO/adapters/claude-code/hooks/guard.sh"
T=$(mktemp -d); T=$(cd "$T" && pwd -P); trap 'rm -rf "$T"' EXIT
export AGENT_WORKFLOW_STATE="$T/st" HOME="$T/home"; mkdir -p "$T/st" "$T/home"
gi() { git init -q -b main "$1" && git -C "$1" -c user.name=t -c user.email=t@t commit -q --allow-empty -m i; }

D="$T/desain"; gi "$D"; mkdir -p "$D/tokens" "$D/prototypes/shared"; git -C "$D" remote add origin https://example.invalid/d.git
A="$T/aplikasi"; gi "$A"; git -C "$A" remote add origin https://example.invalid/a.git
O="$T/lain"; gi "$O"; git -C "$O" remote add origin https://example.invalid/o.git; git -C "$O" remote add upstream https://example.invalid/u.git
echo "$A" > "$T/st/app-roots.txt"

run() { printf '%s' "$1" | "$G" 2>"$T/err" >/dev/null; echo $?; }
bash_() { # expected cwd command
  assert_eq "$1" "$(run "$(jq -cn --arg c "$3" --arg d "$2" '{tool_name:"Bash",tool_input:{command:$c},cwd:$d}')")" "[$1] ${2##*/}\$ $3"
}
edit_() { # expected tool path [cwd]
  assert_eq "$1" "$(run "$(jq -cn --arg t "$2" --arg p "$3" --arg c "${4:-$T}" '{tool_name:$t,tool_input:{file_path:$p},cwd:$c}')")" "[$1] $2 ${3#"$T"/}"
}

echo "-- kode aplikasi produksi (app-roots.txt)"
for t in Edit Write MultiEdit; do edit_ 2 $t "$A/src/Layar.kt"; done
edit_ 2 Edit "$A/baru/dir/x.swift"
edit_ 2 write_file "$A/a.txt"                       # nama tool Gemini
edit_ 0 Edit "$D/prototypes/UX-1/masuk.html"
edit_ 0 Edit "$O/a.txt"
assert_eq yes "$(grep -q 'kode aplikasi produksi' "$T/err" 2>/dev/null; run "$(jq -cn --arg p "$A/a" '{tool_name:"Edit",tool_input:{file_path:$p},cwd:"/"}')" >/dev/null; grep -q 'kode aplikasi produksi' "$T/err" && echo yes || echo no)" "pesan menyebut kode aplikasi produksi"
bash_ 2 "$A" "git commit -am x"
bash_ 2 "$A" "git checkout -b fitur"
bash_ 2 "$T" "git -C $A add ."
bash_ 2 "$A" "git push origin fitur"
bash_ 0 "$A" "git log --oneline -5"
bash_ 0 "$A" "git show HEAD:README.md"
bash_ 0 "$T" "git -C $A status"
bash_ 0 "$A" "git fetch origin"
printf '%s' "$(jq -cn --arg c "*** Begin Patch
*** Update File: $A/x.kt
@@
-a
+b
*** End Patch" '{tool_name:"apply_patch",tool_input:{command:$c},cwd:"/"}')" | "$G" >/dev/null 2>&1
assert_eq 2 $? "[2] apply_patch ke kode aplikasi"
: > "$T/st/app-roots.txt"; edit_ 0 Edit "$A/src/Layar.kt"; echo "$A" > "$T/st/app-roots.txt"   # tanpa daftar: tidak diblokir

echo "-- repo prototipe: agen membuka PR, manusia yang merge"
git -C "$D" checkout -q -b design/UX-12
bash_ 0 "$D" "git push origin design/UX-12"
bash_ 0 "$D" "git push -u origin design/UX-12"
bash_ 2 "$D" "git push origin main"
bash_ 2 "$D" "git push origin HEAD:main"
bash_ 2 "$D" "git push origin design/UX-12:master"
bash_ 2 "$T" "git -C $D push origin main"
bash_ 2 "$D" "gh pr merge 12 --squash"
bash_ 2 "$D" "glab mr merge 12"
bash_ 0 "$D" "gh pr create --draft --title x"
bash_ 0 "$D" "gh pr ready 12"
bash_ 0 "$O" "git push origin main"                 # bukan repo prototipe: push biasa ke main tidak diatur di sini
bash_ 0 "$O" "gh pr merge 3 --squash"
bash_ 2 "$O" "git push --force origin main"
bash_ 2 "$O" "git push upstream fitur"

echo "-- penerbitan dikerjakan workflow, bukan agen"
bash_ 2 "$D" "git push origin gh-pages"
bash_ 2 "$O" "git push origin HEAD:gh-pages"
bash_ 2 "$D" "git push origin :gh-pages"
bash_ 2 "$D" "gh api -X PUT repos/o/r/pages -f source[branch]=main"
bash_ 2 "$D" "gh api repos/o/r/pages --method POST"
bash_ 2 "$D" "gh api -X DELETE repos/o/r/pages"
bash_ 0 "$D" "gh api repos/o/r/pages"
bash_ 0 "$D" "gh api -X GET repos/o/r/pages/builds/latest"
bash_ 0 "$D" "gh api -X POST repos/o/r/issues/1/comments -f body=hai"
bash_ 0 "$D" "gh run list --workflow Terbit --limit 1"

echo "-- tag versi dan worktree tiket"
bash_ 0 "$D" "git push origin v1.2.0"
bash_ 2 "$D" "git push --force origin v1.2.0"
bash_ 2 "$D" "git push origin :v1.2.0"
bash_ 2 "$D" "git push --delete origin v1.2.0"
bash_ 2 "$D" "git push origin +v1.2.0"
bash_ 0 "$D" "git worktree add ../desain-12 -b design/UX-13 origin/main"
bash_ 2 "$D" "git worktree add /tmp/x -b design/UX-14"
bash_ 0 "$D" "git worktree remove ../desain-12"
bash_ 0 "$D" "git worktree remove ../desain-rilis-v1.2.0"
bash_ 2 "$D" "git worktree remove ../desain"
bash_ 2 "$D" "git worktree remove --force ../desain-12"

echo "-- rm -r"
mkdir -p "$D/node_modules" "$D/laporan-uji"
bash_ 0 "$D" "rm -rf node_modules laporan-uji"
bash_ 2 "$D" "rm -rf $O/src"
bash_ 2 "$D" "rm -rf ~/Documents"
bash_ 0 "$D" "rm -rf /tmp/uiux/UX-12"
echo "$O" > "$T/st/design-roots.txt"
bash_ 0 "$D" "rm -rf $O/node_modules"
bash_ 2 "$D" "rm -rf $O/tokens"

echo "-- worktree utama hanya-baca setelah ada worktree tiket"
edit_ 0 Edit "$D/prototypes/UX-12/a.html"
git -C "$D" worktree add -q -b design/UX-20 "$T/desain-20"
edit_ 2 Edit "$D/prototypes/UX-12/a.html"
edit_ 0 Edit "$T/desain-20/prototypes/UX-20/a.html"

echo "-- status tiket"
cat > "$T/st/jira-transitions.json" <<'J'
{"UX":{"allow":["21","31"],"names":{"21":"In Progress","31":"Ready To Review"}}}
J
cat > "$T/st/ticket-status.json" <<'J'
{"github":{"PVT_1":{"allow":["o1","o2"]}},"gitlab":{"g/r":{"allow":["status::todo","status::in-progress"]}}}
J
jira() { # expected tool key id
  assert_eq "$1" "$(run "$(jq -cn --arg t "$2" --arg k "$3" --arg i "$4" '{tool_name:$t,tool_input:{issueIdOrKey:$k,transition:{id:$i}},cwd:"/"}')")" "[$1] $2 $3 → $4"
}
for t in mcp__claude_ai_Atlassian__transitionJiraIssue mcp__Atlassian__transitionJiraIssue mcp__Atlassian_MCP__transitionJiraIssue; do
  jira 0 $t UX-5 21; jira 2 $t UX-5 41; jira 2 $t LAIN-5 21
done
bash_ 0 "$D" "gh project item-edit --project-id PVT_1 --id I --field-id F --single-select-option-id o2"
bash_ 2 "$D" "gh project item-edit --project-id PVT_1 --id I --field-id F --single-select-option-id done9"
bash_ 2 "$D" "gh issue close 12"
bash_ 2 "$D" "glab issue close 12"
bash_ 0 "$D" "glab issue update 12 --unlabel status::todo --label status::in-progress"
bash_ 2 "$D" "glab issue update 12 --label status::done"
bash_ 0 "$D" "gh issue comment 12 --body hai"

echo "-- mode audit hanya-baca"
export AGENT_AUDIT=1
bash_ 2 "$D" "git commit -am x"
bash_ 2 "$D" "git checkout main"
bash_ 2 "$D" "git worktree add ../desain-99 -b design/UX-99"
bash_ 0 "$D" "git log -3"
bash_ 0 "$D" "git show origin/main:prototypes/UX-1/tiket.json"
bash_ 2 "$D" "glab mr create --title x"
bash_ 0 "$D" "glab mr view 3"
edit_ 2 Edit "$D/prototypes/UX-1/a.html"
edit_ 2 Write "$T/desain-20/docs/x.md"
edit_ 0 Write "${TMPDIR:-/tmp}/uiux/audit/20260101-x/laporan.md"
assert_eq 2 "$(run '{"tool_name":"mcp__Atlassian__addCommentToJiraIssue","tool_input":{},"cwd":"/"}')" "[2] audit: komentar Jira"
assert_eq 2 "$(run '{"tool_name":"mcp__Atlassian_MCP__executeWrite","tool_input":{},"cwd":"/"}')" "[2] audit: executeWrite"
assert_eq 0 "$(run '{"tool_name":"mcp__Atlassian__getJiraIssue","tool_input":{},"cwd":"/"}')" "[0] audit: baca Jira"
unset AGENT_AUDIT

echo "-- lain-lain"
assert_eq 0 "$(run '{"tool_name":"Read","tool_input":{"file_path":"/etc/hosts"},"cwd":"/"}')" "[0] tool tak dikenal lolos"
assert_eq 0 "$(run 'bukan json')" "[0] masukan tak terurai lolos"
bash_ 2 "$D" "orca terminal split"
bash_ 2 "$D" "echo x && git push origin main"
bash_ 2 "$D" "sh -c 'git push origin gh-pages'"
bash_ 0 "$D" "echo 'git push origin main'"
echo "guard_test FAILS=$FAILS"; exit $FAILS
