# Adapter: coding agent harness (optional)

Everything in this folder exists only to run the workflow **inside an external coding agent** (Claude Code, Codex
CLI, Gemini CLI, Cursor, OpenCode). The agentic runtime of this repository (`src/agent`, the `agent` command) does
not import, call, or need any of it.

| File | What it does |
| --- | --- |
| `install.sh` | Links `skills/` and `agents/` into the coding agent's folders and registers the guard hook |
| `hooks/guard.sh` | PreToolUse hook: blocks pushes to the main branch, writes to application code, and so on |
| `templates/agent-instructions.md` | Text appended to the coding agent's instruction file |
| `templates/opencode-guard.js` | Bridge from OpenCode tool calls to `guard.sh` |
| `launchd/` | macOS job for `bin/housekeeping.sh` |

In the runtime the same protections are the `governance` context: `PermissionPolicy` (deny by default), checked
inside the agent loop before any tool runs, with the rules in `agent.toml`.

Usage and details: [`docs/pasang.md`](../../docs/pasang.md). Tests: `bash tests/run.sh`.
