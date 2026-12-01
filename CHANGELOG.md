# Changelog

## agentic-1.0 — 2026-12-01

The repository becomes a self-contained agentic runtime. The harness is owned; the model is reached through a port
and can be swapped. The existing specs (skills, roles, flows) are unchanged and are loaded as configuration.

### Added
- `src/agent`: a Domain-Driven Design runtime with four bounded contexts: `workflow` (Epic, Ticket, Role, SkillFlow,
  Skill, Handoff), `execution` (Run, Step, ToolCall, TokenBudget, StopReason), `governance` (PermissionPolicy,
  PathScope, Gate, Approval), and `integration` (model provider, ticket and docs platforms).
- A hand-written agent loop: model, tool_use, policy check, execute, tool_result, record event, repeat.
- Runs persisted as an append-only event log; state, logs, and resume derive from it.
- Use cases: RunTicket, RunEpic, ResumeRun, ApproveGate, RejectGate, ValidateConfig.
- Tools with JSON schemas: `read_file`, `list_dir`, `search_text`, `write_file`, `run_command` (allowlist only),
  `ticket_read`, `ticket_update`.
- Gates: concept direction, shared tokens and components, public site, questions from a role, escalation after
  repeated failure.
- `agent` CLI: `run`, `resume`, `approve`, `reject`, `status`, `logs`, `eval`, `validate-config`. Dry-run is the
  default for anything that writes.
- `agent.toml`: model, budgets, flow roles, gates, and the permission policy.
- An Anthropic `ModelPort` adapter, a scripted fake model, and local file-based ticket and docs platforms.
- Evals per role with the fake model; CI with ruff, mypy, import-linter, tests, config validation, and evals.
- Docs: `runtime.md`, `known-gaps.md`, `glossary.md`, `context-map.md`, `agentic-migration-plan.md`.

### Changed
- `install.sh`, `hooks/guard.sh`, the instruction templates, and the launchd job moved to `adapters/claude-code/`.
  They are optional and only needed to run the workflow inside an external coding agent.

### Hardened before release (found by a second audit, each with a regression test)
- `.git`, `.agent`, and `.env*` are protected at any depth, and in the spec repository too (they were readable
  through the spec alias).
- Command arguments of the form `--option=/absolute` or `--option=../x` are refused.
- A run log with a half-written last line is repaired before the next event is appended (it used to corrupt).
- Handoff files mirror the ticket after a flow is run again (stale files used to stay).
- Secrets are masked in the epic state and handoff files, not only in run logs.
- An unknown ticket size from a role is a failed attempt, not a crash that left the ticket half-updated.
- A flow keeps its mode: dry-run and `--execute` cannot be mixed within one flow.
- A human's refusal at a gate no longer counts towards `policy_denied`.
- A second gate in the same run replaces the first on the ticket.
- Missing credentials and other SDK errors become a model error instead of a traceback.
- Epic ids are validated, so two ids can no longer share one state file; a ticket cannot be listed twice in a batch.
- Unknown sections and keys in `agent.toml` are reported instead of ignored.

### Not included
- Live-model evals, model routing, vector retrieval, parallel agents, real ticket platform adapters, git and PR
  automation. See `docs/known-gaps.md`.
