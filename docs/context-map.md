# Context map

Four bounded contexts. Arrows point from the caller to the callee; every arrow is an application-level call or a
port, never an import of another context's domain.

```mermaid
flowchart LR
  CLI[interfaces/cli] --> W
  CLI --> G
  subgraph core [core domain]
    W[workflow<br/>Epic, Ticket, Role, SkillFlow, Skill, Handoff]
  end
  subgraph supporting
    X[execution<br/>Run, Step, ToolCall, TokenBudget, StopReason]
    G[governance<br/>PermissionPolicy, Gate, Approval]
  end
  subgraph generic
    I[integration<br/>model provider, ticket platform, docs platform]
  end
  W -- "dispatch a role (RoleDispatchPort)" --> X
  X -- "may this role make this call? (PolicyPort)" --> G
  G -- "read and decide a gate (GateLedgerPort)" --> X
  X -- "ModelPort" --> I
  W -- "TicketPlatformPort, DocsPlatformPort" --> I
```

| Relationship | Pattern | How it is kept |
| --- | --- | --- |
| workflow → execution | Customer / supplier | `workflow/application` defines `RoleDispatchPort`; an adapter in `workflow/infrastructure` calls `execution/application` and translates `RunOutcome` into a `Handoff` |
| execution → governance | Customer / supplier | `execution/application` defines `PolicyPort`; an adapter in `governance/infrastructure` wraps `PermissionPolicy` |
| governance → execution | Conformist on events | Gate state is derived from the run's event log; `governance/application` reads and writes it through `GateLedgerPort` |
| execution → integration (model) | Anti-corruption layer | `ModelPort` speaks runtime types only; the provider adapter converts to and from SDK types |
| workflow → integration (ticket, docs) | Anti-corruption layer | Ports plus local file-based adapters; no real platform API in 1.0 |
| specs → workflow | Published language | `skills/`, `agents/`, `skillset.md`, and `agent.toml` are loaded and validated at start-up |

Shared kernel (`src/agent/shared/`): `RunId`, `TicketId`, `DomainError`, `Clock`. Nothing else.

## Layer rule inside each context

`interfaces → application → domain`; `infrastructure` implements ports that `application` defines. Domain modules
import nothing from other layers and do no I/O. Enforced by import-linter (`pyproject.toml`).
