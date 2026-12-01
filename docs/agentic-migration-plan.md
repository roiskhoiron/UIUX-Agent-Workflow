# Agentic migration plan

Goal: turn this repo from a spec-only workflow (instructions for an external coding agent) into a self-contained
runtime that owns the agent loop. The model is reached only through `ModelPort`. The specs stay the source of truth.

## 1. Audit

| File or folder | Class | Depends on | Runtime replacement |
| --- | --- | --- | --- |
| `skills/<38 names>/SKILL.md` | SPEC | Path anchor `~/.agent-workflow/uiux/…`; "Baca dulu" reading lists | Loaded as `Skill`; the anchor is a read-only path alias resolved by the file tools |
| `skills/<5 flows>/SKILL.md` | SPEC, partly HARNESS-DEPENDENT | Slash commands, `$ARGUMENTS`, teammates, `subagent_type`, model ids per role | Loaded as the flow SOP; the step order comes from `skillset.md`; dispatch is done by `RunTicket` |
| `skills/_shared/skillset.md` | SPEC | none | Parsed: flow → ordered skills, and the shared steps (†) |
| `skills/_shared/rules.md`, `design.md`, `kaidah.md`, `report-format.md` | SPEC, partly HARNESS-DEPENDENT | Claude Code memory, Orca, teammates, guard hook | Read by roles through the path alias; the harness parts are replaced by `agent.toml` and `PermissionPolicy` |
| `agents/*.md` | SPEC, partly HARNESS-DEPENDENT | Frontmatter `model:` aliases and `tools:` (Claude Code tool names) | Loaded as `Role` (name, description, instructions). `model` and `tools` are ignored; tools come from the policy in `agent.toml` |
| `hooks/guard.sh` | HARNESS-DEPENDENT | PreToolUse hook JSON of Claude Code, Codex, Gemini CLI, Cursor | `governance` context: `PermissionPolicy` checked inside the loop |
| `install.sh`, `templates/agent-instructions.md`, `templates/opencode-guard.js`, `launchd/` | HARNESS-DEPENDENT | Skill folders and hook settings of each coding agent | Not needed by the runtime; moved to `adapters/claude-code/` as an optional adapter |
| `bin/design-lock.sh`, `preview-port.sh`, `audit-mode.sh` | HARNESS-DEPENDENT | Several agent sessions on one machine | Not needed in 1.0 (no parallel agents); kept for the optional adapter |
| `bin/init-design-repo.sh`, `bin/housekeeping.sh` | SPEC-side tooling | none | Unchanged |
| `templates/design-repo/` | SPEC-side tooling | none | Unchanged; it is the workspace the runtime works in |
| `tests/*.sh` | tests of the above | bash, jq | Unchanged; paths updated when harness files move |
| `agent.toml` | MISSING | | Provider, model, budgets, flow roles, gates, permission policy |
| `pyproject.toml`, `src/agent/` | MISSING | | The runtime |
| Local ticket and docs platform | MISSING | | File-based adapters behind `TicketPlatformPort` and `DocsPlatformPort` |
| `evals/` | MISSING | | Fixtures plus scenarios run with a scripted fake model |

## 2. What the specs define

- **Roles (13):** spv, validator, planner, ux-researcher, information-architect, desainer-visual, prototyper,
  penulis-ux, qa, reviewer, release, auditor, pjm.
- **Skill flows (5):** `validate-tiket`, `develop-tiket`, `rilis-tiket`, `branch-manager`, `audit-issue`. Their
  internal skills, in order, are the flow table in `skillset.md`: 38 UI/UX skills plus 16 shared steps.
- **Approval gates:** choosing a concept direction (large tickets), adding or changing shared tokens and components,
  publishing unreleased design to a public site, a question the role cannot answer, and escalation after repeated
  failure. Visual approval, merge, and Done stay with humans and are outside the runtime.
- **Handoff artifacts:** `validasi.md`, `riset.md`, `rencana.md`, `konsep.md`, `desain.md`, screenshots, the
  hand-over page, all under `docs/tickets/<KODE>/` and `docs/tiket/<KODE>.html` of the prototype repo.
- **Ticket platform:** none configured ("ditanya di awal": Jira, GitHub Projects, GitLab, or none).
  **Docs platform:** default `repo` (files in the prototype repo). So 1.0 uses local file adapters for both.

## 3. Conflicts between the mission and the specs

| # | Conflict | Resolution used |
| --- | --- | --- |
| 1 | The mission's domain has `Epic` owning `Ticket`s; the specs have no epic | `Epic` models the **batch** of `/develop-tiket --batch`. A single ticket runs inside an implicit one-ticket epic. Recorded in the glossary |
| 2 | The specs do not say in machine-readable form which role runs each shared step, where the gates sit, or what each role may touch | `agent.toml` holds exactly that and nothing else; start-up validation cross-checks it against the specs |
| 3 | Several flows branch on state (`rilis-tiket` 3a–3d, `audit-issue`, `branch-manager`) | 1.0 runs every flow linearly in `skillset.md` order with the size filter. Branching is a known gap |
| 4 | Mockup skills need a design platform (FigCraft); the mission's tool list has none | No design tool in 1.0. Those steps end with `butuh_jawaban`, which becomes a gate, as the specs require when the platform is unreachable |
| 5 | The specs give each role a model (`opus`, `sonnet`, …); model routing is a non-goal | One model from `agent.toml` for every role; the role's `model` field is loaded but unused |
| 6 | `CLAUDE.md` requires `bash tests/run.sh` to pass after moving `install.sh` or `hooks/` | The move to `adapters/claude-code/` updates the tests and docs in the same commit |

## 4. Target structure

```text
agent.toml                         runtime configuration
pyproject.toml                     package, ruff, mypy, import-linter, pytest
src/agent/
  shared/                          RunId, TicketId, DomainError, Clock
  workflow/{domain,application,infrastructure}/
  execution/{domain,application,infrastructure}/
  governance/{domain,application,infrastructure}/
  integration/{domain,application,infrastructure}/
  interfaces/cli/                  entry points, composition root, observability, evals
tests/runtime/                     pytest: domain, application, infrastructure, interfaces
evals/                             fixtures for the eval scenarios
adapters/claude-code/              optional harness adapter (install.sh, hooks, templates)
```

## 5. Implementation order

| Phase | Content | Status |
| --- | --- | --- |
| 0 | Audit, glossary, context map, this plan | done |
| 1 | Domain model, pure, with invariant tests | done |
| 2 | Ports, use cases, the agent loop, orchestration | done |
| 3 | Adapters: model, tools, spec loaders, repositories, local platforms, security | done |
| 4 | CLI, observability, evals, CI | done |
| 5 | Docs, harness adapter folder, README, changelog | done |

All five phases are done; what was left out on purpose is in `known-gaps.md`.

## 6. Risks and assumptions

- **Assumption:** the workspace is a prototype repo created by `bin/init-design-repo.sh`; the runtime state lives in
  `.agent/` inside it and is never committed.
- **Assumption:** Python 3.11+ is available where the runtime runs.
- **Risk:** the fake-model evals prove what the harness enforces, not how a real model behaves. Live evals are a
  listed next step.
- **Risk:** `run_command` is limited by an allowlist but is not sandboxed at the network or OS level.
- **Risk:** the provider adapter cannot be exercised against the live API in CI (no key); it is tested against a
  stub client.

## 7. Open questions

1. Which real ticket platform should get the first adapter (Jira, GitHub Projects, GitLab)?
2. Should `Epic` stay mapped to "batch", or should the specs gain an explicit epic concept?
3. Which model should be the default in `agent.toml`?
4. Is a design-platform port (FigCraft) in scope for the next version?
