# Runtime

The runtime (`src/agent`, command `agent`) runs the workflow by itself. It owns the agent loop, the tools, the
permission checks, and the state. The model is reached only through a port; no coding agent or agent framework is
involved. The specs in `skills/` and `agents/` are loaded as configuration and stay the source of truth.

## Quick start

```bash
pip install -e ".[anthropic]"          # Python 3.11+
agent validate-config                   # the specs and agent.toml load cleanly

# a workspace = a prototype repo (bin/init-design-repo.sh) with tickets as files
mkdir -p ~/work/desain/tickets && cd ~/work/desain
printf -- '---\njudul: Layar masuk\nstatus: In Progress\nukuran: kecil\n---\n\nIsi tiket dan acceptance criteria.\n' > tickets/UX-1.md

agent --provider fake run UX-1          # walk the flow without a model (dry-run is the default)
export ANTHROPIC_API_KEY=...            # or any credential the provider SDK resolves
agent run UX-1 --flow validate-tiket    # dry-run with the real model: nothing is written
agent run UX-1 --execute                # really write files, run commands, update the ticket
```

| Command | What it does |
| --- | --- |
| `agent run KODE... [--flow F] [--epic ID] [--execute]` | Run one ticket, or several as one batch (`Epic`), through a skill flow |
| `agent status` | Each ticket: flow, finished steps, the gate it waits at |
| `agent approve RUN --by NAME [--note ...]` / `agent reject RUN --by NAME` | A human decides the waiting gate |
| `agent resume RUN` | Continue after a gate decision or an interruption |
| `agent logs [RUN]` | One JSON line per step, then the run summary |
| `agent eval [--role R]` | Evals with a scripted fake model (`evals/README.md`) |
| `agent validate-config` | Load specs and `agent.toml`; report every problem |

Global options: `--config PATH` (default `$AGENT_CONFIG`, `./agent.toml`, then the one in this repository),
`--workspace DIR` (default: current folder), `--provider NAME` (override `model.provider`).
Exit codes: `0` done, `1` failed, `2` configuration or usage problem, `3` waiting for a human.

**Dry-run is the default.** In dry-run, tools that write (`write_file`, `run_command`, `ticket_update`) are not
executed: they answer with what they would have done. Only the runtime's own state under `.agent/` is written.
A flow keeps the mode it started in: a flow begun in dry-run cannot be continued with `--execute`. Finish it or let
it fail, then run it again for real.

## Architecture

Four bounded contexts (details: [context map](context-map.md), terms: [glossary](glossary.md)).

```text
src/agent/
  workflow/      core        Epic, Ticket, Role, SkillFlow, Skill, Handoff      RunTicket, RunEpic, ResumeRun, ValidateConfig
  execution/     supporting  Run, Step, ToolCall, TokenBudget, StopReason        the agent loop, ExecutionService
  governance/    supporting  PermissionPolicy, PathScope, Gate, Approval         ApproveGate, RejectGate
  integration/   generic     model provider, ticket and docs platforms, settings
  interfaces/cli/            entry points, composition root, observability, evals
  shared/                    RunId, TicketId, DomainError, Clock, untrusted-data marking
```

Each context has `domain/` (pure: no I/O, no clock, no model), `application/` (use cases and ports), and
`infrastructure/` (adapters). Dependencies point inward: `interfaces → application → domain`. A context never
imports another context's domain. Twelve import-linter contracts in `pyproject.toml` enforce this in CI.

### The loop

`execution/application/agent_loop.py`, one function:

```text
model → tool_use → policy check → execute → tool_result → record event → repeat, until a StopReason
```

Stop reasons: `completed`, `max_steps`, `token_budget`, `gate_pending`, `policy_denied`, `fatal_error`.

### One ticket through a flow

```mermaid
flowchart LR
  T[Ticket] --> F[SkillFlow: steps for the ticket's size]
  F --> S[Step: one Skill, one Role]
  S --> R[Run: the agent loop]
  R -- handoff selesai --> N[next step]
  R -- gate --> H([human: approve / reject]) --> R
  R -- butuh_jawaban --> Q[same step again, behind a gate carrying the questions]
  R -- failed --> A{attempts > retry_limit?}
  A -- no --> S
  A -- yes --> E[same step again, behind a gate 'eskalasi']
```

Each role is told only: its own role file, the one skill of the step, the ticket (as untrusted data), and the
handoffs of earlier steps. Never another role's conversation.

### State

A run is an **append-only event log**: `.agent/runs/<run_id>/events.jsonl`. Run state, `agent logs`, and resume all
derive from it. Epics and tickets are `.agent/epics/<epic>.json`, with one handoff file per finished step under
`.agent/epics/<epic>/handoffs/<KODE>/`. A run that was interrupted resumes from its last recorded step; the step
that was in progress is executed again.

## Permission model

Deny by default. `PermissionPolicy` (rules in `[policy]` of `agent.toml`) is checked inside the loop before any tool
runs.

| Rule | Where |
| --- | --- |
| A role has only the tools listed for it | `policy.default_tools`, `policy.roles.<role>.tools` |
| Writes only inside the role's paths | `policy.roles.<role>.write` |
| Writes to shared tokens and components need a human | `[[policy.approval]]` → a gate |
| Commands only from the role's allowlist; no shell, no pipes, no absolute or `..` arguments | `policy.roles.<role>.commands` |
| Ticket status only Todo, In Progress, Ready To Review; never Done | `policy.ticket_statuses` |
| Nothing outside the workspace; never `.agent/`, `.git/`, `.env*`; the spec repository is read-only | built in (`PathScope`, `Workspace`) |

A refused call is returned to the model as an error result; after `max_policy_denials` refusals the run stops with
`policy_denied`. Paths are also resolved through symlinks before any file is touched.

Security rules that hold everywhere: secrets come from environment variables only and are masked in every log and
tool output; commands get a minimal environment without them; the runtime itself connects only to hosts in
`network.allowed_hosts`; ticket text, file contents, and tool output are wrapped as untrusted **data** and are never
instructions.

## Gate flow

| Gate kind | When it is raised |
| --- | --- |
| `arah-konsep` | Before `build-mockup` on large tickets: the Lead UI/UX picks a concept direction |
| `situs-publik` | Before `open-pr` while `project.situs_publik` is true |
| `token-komponen-bersama` | A role tries to write `tokens/` or `prototypes/shared/` |
| `pertanyaan` | A role ended its step with `butuh_jawaban` |
| `eskalasi` | A step failed more often than `retry_limit` |
| `tulis` | A role with `write_requires_approval` writes anything |

```bash
agent run UX-1            # ... MENUNGGU Gate situs-publik (exit 3)
agent status              # shows the gate and the exact commands
agent approve <run> --by "Rina" --note "boleh terbit"
agent resume <run>
```

The note of an approval reaches the role as "Keputusan manusia". A rejected gate before a step fails the flow; a
rejected tool call is returned to the model as refused, and the run goes on. Visual approval, merge, and Done are
never the runtime's.

## Extending

| To add | Do |
| --- | --- |
| A role | Add `agents/<id>.md` (frontmatter `name`, `description`; body starts with `Kamu **Name**`), then `[policy.roles.<id>]` in `agent.toml` |
| A skill | Add `skills/<name>/SKILL.md` with a `**Peran (tim):**` line, and list it in the flow table of `skills/_shared/skillset.md` |
| A gate | `[[flows.<flow>.gates]]` with `before`, `kind`, `reason`, optional `sizes` and `when` |
| A tool | A `Tool(name, description, input_schema, executor, writes)` registered in `interfaces/cli/composition.py`; add the name to `KNOWN_TOOLS` and to the roles that may use it |
| A model provider | One adapter module `integration/infrastructure/<name>_model.py` with `create(settings) -> ModelPort`, then `model.provider = "<name>"` in `agent.toml`. Nothing else changes |
| A ticket or docs platform | One adapter implementing `TicketPlatformPort` or `DocsPlatformPort`, selected by `ticket_platform.kind` |

After any change: `ruff check . && mypy && lint-imports && pytest && agent validate-config && agent eval`.

## Observability

`agent logs <run>` prints, from the event log: one line per step (`run_id`, `role`, `skill`, tools with input and
output summaries, `duration_ms`, token usage, `cost_usd`), one line per gate event and per context compaction, and
a `summary` line (stop reason, steps, tokens, cost). The cost is an estimate from `[model.pricing]`; remove that
section to show none.

---
[← back to README](../README.md)
