# Glossary (ubiquitous language)

The specs are written in Indonesian; the runtime code is written in English. This table is the binding
between the two. A class or method in `src/agent/` uses the **code name**; a spec (`skills/`, `agents/`) uses the
**spec term**. When the two drift, the specs win and the code is renamed.

## Workflow context (core domain)

| Code name | Spec term | Meaning | Source in specs |
| --- | --- | --- | --- |
| `Ticket` | tiket (desain) | One design work item identified by a KODE such as `UX-12` | `skills/_shared/rules.md` → Platform tiket |
| `TicketId` | KODE | Ticket identifier, `LETTERS-digits` | same |
| `TicketStatus` | status tiket | `Todo`, `In Progress`, `Ready To Review`, `Done`. Agents never set `Done` | `rules.md` → Setup status tiket |
| `TicketSize` | ukuran tiket | `kecil`, `sedang`, `besar`; decides which skills run | `skills/_shared/skillset.md`, `skills/size-design` |
| `Epic` | batch (`--batch`) | A group of tickets planned and run together. The specs have no "epic"; the closest spec concept is the batch of `/develop-tiket --batch` | `skills/develop-tiket/SKILL.md` |
| `Role` | peran | An agent role: SPV, Validator, Planner, UX Researcher, Information Architect, Desainer visual, Prototyper, Penulis UX, QA, Reviewer, Release, Auditor, PjM | `agents/*.md` |
| `SkillFlow` | skill flow | One of the five flow commands: `validate-tiket`, `develop-tiket`, `rilis-tiket`, `branch-manager`, `audit-issue` | `skills/<flow>/SKILL.md`, `skillset.md` |
| `Skill` | skill (khas UI/UX) | One of the 38 UI/UX skills, each with its own `SKILL.md` | `skills/<name>/SKILL.md` |
| `Skill` with `shared=True` | langkah bersama (†) | A step shared with the Mobile workflow; defined by one table row, not a `SKILL.md` | `skillset.md` → Langkah bersama |
| `FlowStep` | langkah | One skill executed by one role inside a flow | `skillset.md` flow table |
| `Handoff` | hasil langkah yang diserahkan ke peran berikutnya | What a role returns when its step ends: status, summary, outputs, artifacts, next role. **Not** the "halaman handover" (the developer hand-over page), which is an artifact | `agents/*.md` ("Lapor ke SPV: …") |
| `HandoffStatus` | Siap / Butuh jawaban / Tidak bisa | `selesai`, `butuh_jawaban`, `gagal` | `agents/planner.md` |
| `Catalog` | (seluruh spesifikasi yang termuat) | Roles, skills, and flows loaded from the specs | `agents/`, `skills/` |
| `RoleAssignment` | tugas untuk satu peran | One role, one skill, one ticket: what the workflow hands to execution | `agents/spv.md` ("bagi kerja") |

## Governance context

| Code name | Spec term | Meaning | Source in specs |
| --- | --- | --- | --- |
| `Gate` | gerbang; "berhenti dan tanya" | A point where the run pauses until a human decides | `rules.md` → Selalu berhenti dan tanya; `agents/spv.md` ("tiga gerbang manusia") |
| `Gate.kind` | (jenis gerbang) | A plain string: `arah-konsep`, `token-komponen-bersama`, `situs-publik`, `pertanyaan`, `eskalasi`, `tulis` | same |
| `GateSpec` | (gerbang di sebuah langkah) | A gate a flow requires before a step may start; set in `agent.toml` | `agents/spv.md` |
| `ApprovalRule` | "berhenti dan tanya" untuk token dan komponen bersama | Paths whose writing needs a human | `rules.md` |
| `RolePolicy` | batas satu peran | Tools, write paths, and commands of one role | `agents/*.md` → Tidak boleh |
| `Approval` | izin; persetujuan | A human decision on a gate: who, when, note | `rules.md` |
| `PermissionPolicy` | pagar; "Tidak boleh" | What a role may do: tools, paths, commands. Deny by default | `rules.md` → Selalu diblokir; `agents/*.md` → Tidak boleh |
| `PathScope` | batas berkas | The paths a role may read or write | `agents/prototyper.md`, `agents/qa.md` |

## Execution context (runtime terms; not in the specs)

| Code name | Meaning |
| --- | --- |
| `Run` | One role executing one skill for one ticket: a single agent loop from start to a stop reason |
| `Step` | One iteration of the loop: one model response plus the tool calls it asked for and their results |
| `Turn` | One model response and the tool results gathered for it so far; becomes a `Step` once complete |
| `ToolCall` / `ToolResult` | A tool request from the model and what the runtime returned |
| `TokenBudget` | The token ceiling of a run |
| `StopReason` | Why a run stopped: `completed`, `max_steps`, `token_budget`, `gate_pending`, `policy_denied`, `fatal_error` |
| `RunId` | Run identifier |

## Domain events

`RunStarted`, `StepCompleted`, `GateRequested`, `GateApproved`, `GateRejected`, `HandoffProduced`, `RunCompleted`,
`RunFailed`, plus `ContextCompacted` (old tool results were dropped to stay within the context budget).

## Terms deliberately not used in code

| Spec or harness term | Why |
| --- | --- |
| teammate, `subagent_type`, panel split | Claude Code agent teams; the runtime dispatches roles sequentially |
| slash command (`/validate-tiket`) | The runtime calls a flow by name: `agent run KODE --flow validate-tiket` |
| memory project | Replaced by `agent.toml` plus the workspace |
| guard / hook | Replaced by `PermissionPolicy`, enforced inside the loop |
