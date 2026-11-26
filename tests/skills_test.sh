#!/usr/bin/env bash
# 5 skill flow + 38 skill khas UI/UX: frontmatter benar, terdaftar di skillset.md, dan flow hanya merujuk skill yang ada.
source "$(dirname "$0")/lib.sh"
REPO="$(cd "$(dirname "$0")/.." && pwd -P)"
SK="$REPO/skills"; SET="$SK/_shared/skillset.md"
fm() { awk -v k="$2" 'NR==1&&$0!="---"{exit} NR>1&&$0=="---"{exit} NR>1&&index($0,k": ")==1{print substr($0,length(k)+3)}' "$1"; }

FLOW="validate-tiket develop-tiket rilis-tiket branch-manager audit-issue"
RISET="frame-problem review-literature benchmark-patterns read-analytics plan-interview plan-usability-test synthesize-research define-metrics"
STRATEGI="size-design map-journey structure-ia write-flow inventory-screens check-design-system"
PROTO="setup-design explore-concepts build-mockup build-tokens scaffold-prototype build-components build-screens wire-states wire-interactions write-microcopy design-motion revise-prototype"
EVAL="critique-concepts sync-mockup test-states lint-tokens check-a11y-live evaluate-heuristics walkthrough-cognitive capture-live compare-design"
HANDOFF="write-docs-page deploy-preview publish-docs"
KHAS="$RISET $STRATEGI $PROTO $EVAL $HANDOFF"
BERSAMA="setup-board setup-docs read-ticket sync-docs find-related write-report post-decision gate-validation setup-worktree review-code open-pr post-summary move-ticket read-feedback write-release-notes split-questions"

assert_eq 38 "$(echo $KHAS | wc -w | tr -d ' ')" "38 skill khas: 8 riset + 6 strategi + 12 prototipe + 9 evaluasi + 3 handoff"
assert_eq 43 "$(find "$SK" -mindepth 1 -maxdepth 1 -type d ! -name _shared | wc -l | tr -d ' ')" "43 folder skill"

for n in $FLOW $KHAS; do
  f="$SK/$n/SKILL.md"
  assert_eq yes "$([ -f "$f" ] && echo yes || echo no)" "skills/$n/SKILL.md ada"
  [ -f "$f" ] || continue
  assert_eq "$n" "$(fm "$f" name)" "$n: name = nama folder"
  d=$(fm "$f" description)
  assert_eq yes "$([ ${#d} -ge 60 ] && echo yes || echo no)" "$n: description cukup jelas"
  assert_eq yes "$(printf '%s' "$d" | grep -q 'kata kunci' && echo yes || echo no)" "$n: description punya kata kunci"
  assert_eq yes "$(grep -q 'skills/_shared/rules.md' "$f" && echo yes || echo no)" "$n: merujuk rules.md"
done
for n in $FLOW; do
  assert_eq yes "$([ -n "$(fm "$SK/$n/SKILL.md" argument-hint)" ] && echo yes || echo no)" "$n: argument-hint"
  assert_eq yes "$(grep -q '^## Berhenti lebih awal' "$SK/$n/SKILL.md" && echo yes || echo no)" "$n: bagian berhenti lebih awal"
done
for n in $KHAS; do
  f="$SK/$n/SKILL.md"
  assert_eq yes "$(grep -q '^\*\*Bidang:\*\*' "$f" && echo yes || echo no)" "$n: menyebut bidang"
  assert_eq yes "$(grep -q '^## Langkah\|^## Mode ' "$f" && echo yes || echo no)" "$n: punya langkah"
  assert_eq yes "$(grep -q '^## Tidak boleh' "$f" && echo yes || echo no)" "$n: punya larangan"
  assert_eq yes "$(grep -qF "\`$n\`" "$SET" && echo yes || echo no)" "$n: terdaftar di skillset.md"
done

# nama skill yang disebut di skillset.md dan di flow = skill khas yang ada, atau langkah bersama
known=" $FLOW $KHAS $BERSAMA "
for f in "$SET" $(for n in $FLOW; do echo "$SK/$n/SKILL.md"; done); do
  for s in $(grep -oE '`[a-z]+(-[a-z0-9]+)+`†?' "$f" | tr -d '`†' | sort -u); do
    case $s in
      # bukan nama skill: flag, berkas, token, kelas, nilai
      agent-workflow|lint-tokens-*|gh-pages|rencana-usulan|wawancara-panduan|uji-kegunaan-rencana|card-sorting|design-roots|app-roots|ticket-status|jira-transitions|report-format|update-index|check-links|init-design-repo|design-lock|preview-port|audit-mode|test-states-*|a11y-check|compare-shots|state-tak-dikenal) continue;;
    esac
    case $known in *" $s "*) ;; *) assert_eq "skill atau langkah bersama" "tidak dikenal" "$(basename "$(dirname "$f")")/$(basename "$f"): \`$s\`";; esac
  done
done
for s in $BERSAMA; do
  assert_eq yes "$(grep -qE "^\| \`$s\` \|" "$SET" && echo yes || echo no)" "langkah bersama $s didefinisikan di skillset.md"
  assert_eq no "$([ -d "$SK/$s" ] && echo yes || echo no)" "langkah bersama $s bukan folder skill"
done

# tiap flow menyebut semua skill khas miliknya menurut rancangan
has() { grep -qF "\`$2\`" "$SK/$1/SKILL.md" && echo yes || echo no; }
for s in setup-design size-design frame-problem review-literature benchmark-patterns read-analytics plan-interview synthesize-research inventory-screens check-design-system; do
  assert_eq yes "$(has validate-tiket $s)" "validate-tiket memanggil $s"
done
for s in map-journey structure-ia write-flow explore-concepts critique-concepts build-mockup build-tokens scaffold-prototype build-components build-screens wire-states wire-interactions write-microcopy design-motion sync-mockup test-states check-a11y-live lint-tokens evaluate-heuristics walkthrough-cognitive write-docs-page deploy-preview; do
  assert_eq yes "$(has develop-tiket $s)" "develop-tiket memanggil $s"
done
for s in plan-usability-test synthesize-research revise-prototype define-metrics build-tokens publish-docs; do
  assert_eq yes "$(has rilis-tiket $s)" "rilis-tiket memanggil $s"
done
for s in build-tokens publish-docs; do assert_eq yes "$(has branch-manager $s)" "branch-manager memanggil $s"; done
for s in capture-live compare-design evaluate-heuristics check-a11y-live read-analytics; do
  assert_eq yes "$(has audit-issue $s)" "audit-issue memanggil $s"
done

# pagar yang tidak boleh hilang dari aturan bersama
R="$SK/_shared/rules.md"
for p in 'Menambah atau mengubah token' 'situs publik' 'Memilih arah konsep' 'kode aplikasi produksi' 'gh-pages'; do
  assert_eq yes "$(grep -q "$p" "$R" && echo yes || echo no)" "rules.md memuat pagar: $p"
done
for p in 'Kuat' 'Sedang' 'Lemah' 'Hipotesis' 'tidak mengarang' 'tidak berpura-pura menjadi pengguna'; do
  assert_eq yes "$(grep -qi "$p" "$SK/_shared/kaidah.md" && echo yes || echo no)" "kaidah.md memuat: $p"
done
echo "skills_test FAILS=$FAILS"; exit $FAILS
