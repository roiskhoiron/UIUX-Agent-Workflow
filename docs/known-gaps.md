# Known gaps (agentic-1.0)

What this version does not do, and why. Nothing here is hidden behind a passing test.

## Not in 1.0 (next steps)

| Gap | Why it is out | What it would take |
| --- | --- | --- |
| **Evals against a live model** | No key in CI, and they cost money | A second eval mode that runs the same scenarios with the real provider and judges behaviour, not only enforcement |
| **Model routing** | Kept simple: one model for every role | Read each role's `model` from `agents/*.md` (already loaded, unused) or from `agent.toml`, and pick the adapter per run |
| **Vector retrieval** | Roles read files with `read_file` and `search_text` | A retrieval port; not needed while specs and prototypes fit in context |
| **Parallel agents** | Runs are dispatched one after another | Per-ticket locks and a concurrent dispatcher; `bin/design-lock.sh` shows which resources need locks |

## Never run against a real service

| Part | What was verified | What was not |
| --- | --- | --- |
| Anthropic adapter | Request and response shapes through the real SDK against a local stub server; retries of transient errors; error mapping | **No request was ever sent to the real API.** `fallbacks`, prompt caching, and thinking-block replay are built from the SDK's documented surface and are unproven live |
| A real role doing a real step | Nothing | The prompts (role + skill + runtime rules) have not been read by a real model. Expect tuning |
| CI workflow | The same commands pass locally | The workflow file itself has not run on GitHub |

## Simplifications in how the specs are run

| Gap | Effect |
| --- | --- |
| **Flows run linearly.** `rilis-tiket`, `branch-manager`, and `audit-issue` branch on state in their SOPs (for example `rilis-tiket` 3a–3d) | The runtime runs every step of the flow table in order. Use `validate-tiket` and `develop-tiket`; treat the other three as loadable but not faithfully executed |
| **`rilis-tiket` and `branch-manager` share one step list**, because `skillset.md` lists them in one row | They are the same sequence here |
| **No design platform tool.** The specs' mockup steps need FigCraft or Figma | Steps such as `build-mockup` and `sync-mockup` can only work with files. A role that needs the design platform should end with `butuh_jawaban`, which becomes a gate |
| **Ticket size "sedang, bila navigasi berubah"** | `map-journey` and `structure-ia` run for large tickets only |
| **No git or PR automation.** Roles may run `git add` and `git commit` where allowed; nothing pushes, opens a PR, or creates a worktree | `setup-worktree`, `open-pr`, `deploy-preview`, and `publish-docs` cannot do what their specs describe. Humans push and open PRs |
| **Audit mode is not a separate switch** | `audit-issue` is read-only only because the `auditor` policy has no write tools |
| **`Epic` is the specs' "batch"** | The specs have no epic; see the glossary |
| **Role `model` and `tools` frontmatter are ignored** | They are harness settings; the runtime uses `agent.toml` |

## Platforms

- Ticket platform: local files only (`tickets/<KODE>.md`). No Jira, GitHub Projects, or GitLab adapter.
- Docs platform: local files only (`docs/tickets/<KODE>/`).

## Security limits

- **`run_command` is not sandboxed.** The allowlist, the missing shell, and the argument checks limit what can be
  started; they do not confine what an allowed program does. `node tools/test-states.cjs --base <url>` can reach
  the network, and `npm run tokens` runs whatever `package.json` says. The network allowlist covers only the
  runtime's own connections.
- **Prompt injection is contained, not prevented.** Untrusted text is marked as data and the policy blocks what an
  obeying model would try outside its scope. Inside its scope a misled model can still write wrong content.
- **Redaction is by value.** A secret is masked only if its value is in a variable listed in `[secrets] env`.
- **`search_text` runs the model's regular expression as is.** A pathological pattern can keep the process busy;
  there is no time limit on a search.
- **Dry-run is not a preview of real behaviour.** Write tools are skipped, so a role cannot see the result of its
  own writes during a dry-run.

## Robustness

- Context compaction drops old tool results. For providers that bind thinking to the conversation, the adapter
  then sends history without thinking blocks, so reasoning continuity is lost after the first compaction.
- A step interrupted between a tool's side effect and the event write is executed again on resume. `write_file` is
  idempotent; an allowed command with side effects may run twice.
- One process per workspace is assumed. There is no lock on `.agent/`.
- A ticket can be run on its own and inside a batch; the two keep separate progress. Use one or the other.
- Token counts for the budget are the provider's usage numbers; the context-size estimate is four characters per
  token.

---
[← back to README](../README.md)
